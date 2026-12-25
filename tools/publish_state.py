#!/usr/bin/env python3
"""Upload the sync state the published catalog was built from.

Writes, outside the published catalog, to <write_prefix>/sync/:

- listing.parquet: the bucket listing (work/listing/objects.parquet)
- probe.parquet: the GeoTIFF header of every tile (work/sync/probe.parquet)
- checksums.parquet: the sha256 of every hashed tile (work/sync/checksums.parquet)
- events.json: the NOAA folders of the published collections (work/sync/events.json)

--progress-only uploads only probe.parquet and checksums.parquet: facts about
NOAA's files, kept from a run that stopped before publishing.

tools/sync.py writes the last two and compares the next run with all three.
Run this only after tools/publish.py --confirm succeeded: the state must
never get ahead of the published catalog, or a change would be skipped.

Run: .venv/bin/python tools/publish_state.py [--via-proxy] --confirm
"""
from __future__ import annotations

import argparse
import sys

import publish
from sync import OUT, PROGRESS


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--confirm", action="store_true", help="actually upload")
    parser.add_argument("--progress-only", action="store_true",
                        help="upload only the probe and checksum state (a run that published nothing)")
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
    names = PROGRESS if args.progress_only else ["probe.parquet", "checksums.parquet", "events.json",
                                                 "listing.parquet"]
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
    for name in names:
        kind = "application/json" if name.endswith(".json") else "application/vnd.apache.parquet"
        client.upload_file(str(OUT[name]), bucket, f"{prefix}/sync/{name}", ExtraArgs={"ContentType": kind})
    print("uploaded the sync state")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
