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
  last, then pending.json set to not pending, but only if the live
  pending.json carries this run's id. A rerun of an older run's state
  job leaves a newer run's pending flag in place.

The run id is GITHUB_RUN_ID, or for a by-hand publish the id
--mark-pending saved in work/sync/run-id.

tools/sync.py writes the last two and compares the next run with all three.
Run this only after tools/publish.py --confirm succeeded: the state must
never get ahead of the published catalog, or a change would be skipped.

Run: .venv/bin/python tools/publish_state.py [--via-proxy] --confirm
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import publish
from sync import OUT, PENDING, PROGRESS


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
    # The listing last: sync.py diffs against it, so a run that dies midway
    # leaves the old listing and the next run redoes the work.
    key = f"{prefix}/sync/pending.json"
    run = run_id(create=args.mark_pending)
    if args.mark_pending or args.progress_only:
        # Pending first: a failure after it errs towards one more rebuild.
        events = set(previous_pending_events())
        if OUT["events.json"].exists() and args.mark_pending:
            events |= set(json.loads(OUT["events.json"].read_text()))
        put_json(client, bucket, key, {"pending": True, "run": run, "events": sorted(events)})
    for name in names:
        kind = "application/json" if name.endswith(".json") else "application/vnd.apache.parquet"
        client.upload_file(str(OUT[name]), bucket, f"{prefix}/sync/{name}", ExtraArgs={"ContentType": kind})
    if not (args.mark_pending or args.progress_only):
        live = get_json(client, bucket, key)
        if live.get("pending") and live.get("run") != run:
            print(f"pending.json belongs to run {live.get('run')}, not {run}: left pending, so the next "
                  "run rebuilds")
        else:
            put_json(client, bucket, key, {"pending": False, "run": run, "events": []})
    print("uploaded the sync state")
    return 0


def previous_pending_events() -> list[str]:
    """The events of the pending.json this run fetched (tools/sync.py)."""
    path = PENDING
    if not path.exists():
        return []
    doc = json.loads(path.read_text())
    return doc.get("events", []) if doc.get("pending") else []


def run_id(create: bool) -> str:
    """GITHUB_RUN_ID, or the by-hand id saved in work/sync/run-id."""
    if os.environ.get("GITHUB_RUN_ID"):
        return os.environ["GITHUB_RUN_ID"]
    path = PENDING.with_name("run-id")
    if create or not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"manual-{int(time.time())}\n")
    return path.read_text().strip()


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
