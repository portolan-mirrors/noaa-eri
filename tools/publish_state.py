#!/usr/bin/env python3
"""Upload the sync state the published catalog was built from.

Writes, outside the published catalog, to <write_prefix>/sync/:

- listing.parquet: the bucket listing (work/listing/objects.parquet)
- probe.parquet: the GeoTIFF header of every tile (work/sync/probe.parquet)
- checksums.parquet: the sha256 of every hashed tile (work/sync/checksums.parquet)
- events.json: the NOAA folders of the published collections (work/sync/events.json)

and sync/pending.json, which says whether the next run must rebuild even
with nothing new in NOAA's bucket:

- --mark-pending, before the publish: pending, with the events about to
  be published and this run's id. If the publish, the commit or the state
  upload then fails, the next run rebuilds (so git catches up) and still
  knows the events that publish added.
- --progress-only: only probe.parquet and checksums.parquet (facts about
  NOAA's files, kept from a run that stopped before publishing), and
  pending, since those facts are not published yet.
- the full upload, after the commit: the four files, listing.parquet
  last, then pending.json set to not pending.

pending.json also holds the sequence number of the run that last wrote the
state. A run whose number is lower (a rerun of an older run's job) uploads
nothing, so it cannot roll back a newer run's state or pending flag.

tools/sync.py writes the last two and compares the next run with all three.
Run this only after tools/publish.py --confirm succeeded: the state must
never get ahead of the published catalog, or a change would be skipped.

Run: .venv/bin/python tools/publish_state.py [--via-proxy] --confirm
"""
from __future__ import annotations

import argparse
import json
import sys

import publish
from sync import OUT, PROGRESS, SEQ_FILE


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--confirm", action="store_true", help="actually upload")
    parser.add_argument("--progress-only", action="store_true",
                        help="upload only the probe and checksum state (a run that published nothing)")
    parser.add_argument("--mark-pending", action="store_true",
                        help="only record that a publish is starting (before publish.py)")
    parser.add_argument("--via-proxy", action="store_true",
                        help="write through data.source.coop (see publish.py)")
    args = parser.parse_args()
    config = publish.load_config()
    stale = publish.unedited_sentinels(config)
    if stale:
        sys.exit(f"catalog.publish.yaml still carries template values: {', '.join(stale)}")
    if args.via_proxy:
        config = publish.via_proxy(config)
    bucket, prefix = publish.split_s3_uri(config["write_prefix"])
    if args.mark_pending:
        names = []
    elif args.progress_only:
        names = PROGRESS
    else:
        names = ["probe.parquet", "checksums.parquet", "events.json", "listing.parquet"]
    missing = [str(OUT[n]) for n in names if not OUT[n].exists()]
    if missing:
        sys.exit(f"missing {', '.join(missing)}; run tools/sync.py first")
    for name in names:
        print(f"target: s3://{bucket}/{prefix}/sync/{name}")
    if not args.confirm:
        print("dry run. re-run with --confirm to upload.")
        return 0
    client = publish.s3_client(publish.aws_session(config), config)
    key = f"{prefix}/sync/pending.json"
    seq = run_seq(client, bucket, key)
    live = get_json(client, bucket, key)
    if live.get("seq", 0) > seq:
        # A newer run already wrote the state: this one is superseded (a
        # rerun of an older job), and must not roll the state back.
        print(f"superseded: the live state is from run {live['seq']}, this is run {seq}; nothing uploaded")
        return 0
    if args.mark_pending or args.progress_only:
        # Pending first: a failure after it errs towards one more rebuild.
        # Keep the events of any live pending flag: a publish not yet
        # committed may have added some.
        events = set(live.get("events", [])) if live.get("pending") else set()
        if args.mark_pending and OUT["events.json"].exists():
            events |= set(json.loads(OUT["events.json"].read_text()))
        put_json(client, bucket, key, {"pending": True, "seq": seq, "events": sorted(events)})
    # The listing last: sync.py diffs against it, so a run that dies midway
    # leaves the old listing and the next run redoes the work.
    for name in names:
        kind = "application/json" if name.endswith(".json") else "application/vnd.apache.parquet"
        client.upload_file(str(OUT[name]), bucket, f"{prefix}/sync/{name}", ExtraArgs={"ContentType": kind})
    if not (args.mark_pending or args.progress_only):
        if get_json(client, bucket, key).get("seq", 0) > seq:
            print("a newer run marked the state pending meanwhile: left pending, so the next run rebuilds")
        else:
            put_json(client, bucket, key, {"pending": False, "seq": seq, "events": []})
    print("uploaded the sync state")
    return 0


def run_seq(client, bucket: str, key: str) -> int:
    """This run's sequence number: one more than the pending.json the run
    started from. tools/sync.py writes it to work/sync/run-seq when it
    fetches the state; a by-hand publish takes it from the live file at
    --mark-pending and keeps it there for the later uploads."""
    if SEQ_FILE.exists():
        return int(SEQ_FILE.read_text())
    seq = get_json(client, bucket, key).get("seq", 0) + 1
    SEQ_FILE.parent.mkdir(parents=True, exist_ok=True)
    SEQ_FILE.write_text(f"{seq}\n")
    return seq


def get_json(client, bucket: str, key: str) -> dict:
    try:
        return json.loads(client.get_object(Bucket=bucket, Key=key)["Body"].read())
    except client.exceptions.NoSuchKey:
        return {}


def put_json(client, bucket: str, key: str, doc: dict) -> None:
    client.put_object(Bucket=bucket, Key=key, Body=(json.dumps(doc) + "\n").encode(),
                      ContentType="application/json")


if __name__ == "__main__":
    raise SystemExit(main())
