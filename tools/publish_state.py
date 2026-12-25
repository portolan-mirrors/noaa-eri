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

pending.json also holds the sequence number and id of the run that last
wrote the state, and every write of it is conditional on the version read.
A pending mark or progress upload must find the state its run started
from; the full upload must find its own run's pending mark. Anything else
(an older job rerun, a twin run, a by-hand publish meanwhile) uploads
nothing and fails, so no run rolls back another's state or pending flag.
Never delete pending.json: it holds the order.

tools/sync.py writes the last two and compares the next run with all three.
Run this only after tools/publish.py --confirm succeeded: the state must
never get ahead of the published catalog, or a change would be skipped.

Run: .venv/bin/python tools/publish_state.py [--via-proxy] --confirm
"""
from __future__ import annotations

import argparse
import json
import sys
import uuid

import publish
from sync import OUT, PROGRESS, RUN_FILE, SEQ_FILE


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
    live, etag = get_json(client, bucket, key)
    if not live and object_exists(client, bucket, f"{prefix}/sync/listing.parquet"):
        # The order lives in pending.json: without it, an old job could
        # pass for a new one. Never delete it.
        sys.exit("sync/pending.json is missing while sync/listing.parquet exists; restore it before "
                 "uploading")
    seq, run = identity(live)
    full = not (args.mark_pending or args.progress_only)
    why = refused(live, seq, run, full)
    if why:
        sys.exit(f"{why}; nothing uploaded")
    if not full:
        # Pending first: a failure after it errs towards one more rebuild.
        # Keep the events of any live pending flag: a publish not yet
        # committed may have added some.
        events = set(live.get("events", [])) if live.get("pending") else set()
        if args.mark_pending and OUT["events.json"].exists():
            events |= set(json.loads(OUT["events.json"].read_text()))
        put_json(client, bucket, key, {"pending": True, "seq": seq, "run": run, "events": sorted(events)}, etag)
    # The listing last: sync.py diffs against it, so a run that dies midway
    # leaves the old listing and the next run redoes the work.
    for name in names:
        kind = "application/json" if name.endswith(".json") else "application/vnd.apache.parquet"
        client.upload_file(str(OUT[name]), bucket, f"{prefix}/sync/{name}", ExtraArgs={"ContentType": kind})
    if full:
        live, etag = get_json(client, bucket, key)
        why = refused(live, seq, run, full)
        if why:
            sys.exit(f"{why}: pending left set, so the next run rebuilds")
        put_json(client, bucket, key, {"pending": False, "seq": seq, "run": run, "events": []}, etag)
    print("uploaded the sync state")
    return 0


def refused(live: dict, seq: int, run: str, full: bool) -> str | None:
    """Why this run may not write the state, or None.

    The full upload (after the commit) must find its own pending flag, as
    its --mark-pending left it. A pending mark or a progress upload must
    find the state it started from (number seq - 1), or its own earlier
    write (a retry). Anything else is a newer or an unrelated run's state,
    which this run would roll back; that includes a state reset behind an
    old job's back."""
    own = live.get("seq") == seq and live.get("run") == run
    if full:
        return None if own and live.get("pending") else (
            f"the live state is run {live.get('run')} #{live.get('seq')}, not this run's pending mark "
            f"({run} #{seq})")
    if own or live.get("seq", 0) == seq - 1:
        return None
    return f"the live state is run {live.get('run')} #{live.get('seq')}; this run ({run} #{seq}) started from #{seq - 1}"


def identity(live: dict) -> tuple[int, str]:
    """This run's sequence number and id. tools/sync.py writes both when it
    fetches the state (work/sync/run-seq, work/sync/run-id: the number is
    one more than the state it started from, the id is GITHUB_RUN_ID). A
    by-hand publish, after tools/sync.py --compact-state-only cleared them,
    takes the next number from the live state and a random id at
    --mark-pending, and keeps both for its later uploads."""
    if not SEQ_FILE.exists() or not RUN_FILE.exists():
        SEQ_FILE.parent.mkdir(parents=True, exist_ok=True)
        SEQ_FILE.write_text(f"{live.get('seq', 0) + 1}\n")
        RUN_FILE.write_text(f"manual-{uuid.uuid4().hex[:12]}\n")
    return int(SEQ_FILE.read_text()), RUN_FILE.read_text().strip()


def object_exists(client, bucket: str, key: str) -> bool:
    try:
        client.head_object(Bucket=bucket, Key=key)
        return True
    except Exception as exc:  # noqa: BLE001 - botocore raises ClientError with a 404 code
        if getattr(exc, "response", {}).get("Error", {}).get("Code") in ("404", "NoSuchKey", "NotFound"):
            return False
        raise


def get_json(client, bucket: str, key: str) -> tuple[dict, str | None]:
    """The document and its ETag, or ({}, None) when there is none."""
    try:
        resp = client.get_object(Bucket=bucket, Key=key)
    except client.exceptions.NoSuchKey:
        return {}, None
    return json.loads(resp["Body"].read()), resp["ETag"]


def put_json(client, bucket: str, key: str, doc: dict, etag: str | None) -> None:
    """Write doc only if the object is still the version read (etag), or
    still absent: a writer that slipped in between makes this fail (HTTP
    412) instead of being overwritten. Both data.source.coop and S3 honour
    the condition."""
    cond = {"IfMatch": etag} if etag else {"IfNoneMatch": "*"}
    try:
        client.put_object(Bucket=bucket, Key=key, Body=(json.dumps(doc) + "\n").encode(),
                          ContentType="application/json", **cond)
    except Exception as exc:  # noqa: BLE001 - botocore ClientError
        if getattr(exc, "response", {}).get("Error", {}).get("Code") == "PreconditionFailed":
            sys.exit("another run wrote sync/pending.json meanwhile; nothing more uploaded")
        raise


if __name__ == "__main__":
    raise SystemExit(main())
