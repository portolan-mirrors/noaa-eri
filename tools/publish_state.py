#!/usr/bin/env python3
"""Upload the sync state the published catalog was built from.

The state lives outside the published catalog, under <write_prefix>/sync/:

- state.json, the manifest: the number and id of the run that wrote it, a
  generation id fixed when the state was first created, whether a publish
  is pending (with the events it publishes), and the path of each file.
- runs/<seq>-<run>/: the files one run uploaded, never overwritten:
  listing.parquet (the bucket listing), probe.parquet (the GeoTIFF header
  of every tile), checksums.parquet (the sha256 of every hashed tile) and
  events.json (the NOAA folders of the published collections).

tools/sync.py reads the manifest, then the files it names. A run changes
the state only by replacing the manifest, conditionally on the version it
read (If-Match; If-None-Match when there is none), so a superseded writer
fails without touching the files of the state that superseded it.

Modes:

- --mark-pending, before the publish: the manifest says pending, with the
  events about to be published. If the publish, the commit or the state
  upload then fails, the next run rebuilds (so git catches up) and still
  knows the events that publish added.
- --progress-only: probe.parquet and checksums.parquet (facts about NOAA's
  files, from a run that stopped before publishing); the manifest keeps the
  other files and says pending.
- the full upload, after the commit: all four files, and the manifest says
  not pending.

A pending mark or a progress upload must find the manifest its run started
from (tools/sync.py saved it in work/sync/run-base.json), or its own earlier
write. The full upload must find its own run's pending mark. Anything else
uploads nothing and fails. The first state ever needs --init; without it an
absent manifest is refused, so deleting sync/state.json cannot let an old
job in. Never delete state.json.

Run: .venv/bin/python tools/publish_state.py [--via-proxy] [--mark-pending | --progress-only] [--init] --confirm
"""
from __future__ import annotations

import argparse
import json
import sys
import uuid

import publish
from sync import BASE_FILE, OUT, PROGRESS, RUN_FILE, SEQ_FILE

ALL = ["probe.parquet", "checksums.parquet", "events.json", "listing.parquet"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--confirm", action="store_true", help="actually upload")
    parser.add_argument("--progress-only", action="store_true",
                        help="upload only the probe and checksum state (a run that published nothing)")
    parser.add_argument("--mark-pending", action="store_true",
                        help="only record that a publish is starting (before publish.py)")
    parser.add_argument("--init", action="store_true",
                        help="create the first state (no sync/state.json exists yet)")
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
    names = [] if args.mark_pending else PROGRESS if args.progress_only else ALL
    missing = [str(OUT[n]) for n in names if not OUT[n].exists()]
    if missing:
        sys.exit(f"missing {', '.join(missing)}; run tools/sync.py first")
    if not args.confirm:
        print(f"dry run: would upload {', '.join(names) or 'no file'} and the manifest under "
              f"s3://{bucket}/{prefix}/sync/; re-run with --confirm")
        return 0
    client = publish.s3_client(publish.aws_session(config), config)
    key = f"{prefix}/sync/state.json"
    live, etag = get_json(client, bucket, key)
    if not live and not args.init:
        sys.exit("sync/state.json is missing. If this is the first state, pass --init; otherwise restore it.")
    if live and args.init:
        sys.exit("--init, but sync/state.json exists")
    base, seq, run = identity(live)
    full = not (args.mark_pending or args.progress_only)
    why = refused(live, base, seq, run, full)
    if why:
        sys.exit(f"{why}; nothing uploaded")

    files = dict(live.get("files", {}))
    run_dir = f"runs/{seq}-{run}"
    for name in names:
        kind = "application/json" if name.endswith(".json") else "application/vnd.apache.parquet"
        client.upload_file(str(OUT[name]), bucket, f"{prefix}/sync/{run_dir}/{name}",
                           ExtraArgs={"ContentType": kind})
        files[name] = f"{run_dir}/{name}"
    if full:
        manifest = {"pending": False, "events": []}
    else:
        # Keep the events of a live pending mark: a publish not yet
        # committed may have added some.
        events = set(live.get("events", [])) if live.get("pending") else set()
        if args.mark_pending and OUT["events.json"].exists():
            events |= set(json.loads(OUT["events.json"].read_text()))
        manifest = {"pending": True, "events": sorted(events)}
    manifest.update(seq=seq, run=run, generation=live.get("generation") or uuid.uuid4().hex, files=files)
    put_json(client, bucket, key, manifest, etag)
    print(f"state {'marked pending' if args.mark_pending else 'uploaded'}: run {run} #{seq}")
    return 0


def refused(live: dict, base: dict, seq: int, run: str, full: bool) -> str | None:
    """Why this run may not replace the manifest, or None.

    own: the live manifest is this run's (same number and id; ids are a
    GITHUB_RUN_ID or random, so no other run has them).
    The full upload needs its own pending mark. A pending mark or progress
    upload needs its own earlier write, or exactly the manifest its run
    started from (number, id and generation); anything else is another
    run's newer state, which replacing would roll back."""
    ident = (live.get("seq"), live.get("run"), live.get("generation"))
    own = live.get("seq") == seq and live.get("run") == run
    if full:
        if own and live.get("pending"):
            return None
        return f"the live state is run {ident[1]} #{ident[0]}, not this run's pending mark ({run} #{seq})"
    if own or ident == (base.get("seq"), base.get("run"), base.get("generation")):
        return None
    return (f"the live state is run {ident[1]} #{ident[0]}; this run ({run} #{seq}) started from "
            f"run {base.get('run')} #{base.get('seq')}")


def identity(live: dict) -> tuple[dict, int, str]:
    """This run's base manifest, number and id. tools/sync.py writes them
    when it fetches the state. A by-hand publish (tools/sync.py
    --compact-state-only clears them) takes the live manifest as its base,
    the next number and a random id at --mark-pending, and keeps them for
    its later uploads."""
    if not (BASE_FILE.exists() and SEQ_FILE.exists() and RUN_FILE.exists()):
        BASE_FILE.parent.mkdir(parents=True, exist_ok=True)
        BASE_FILE.write_text(json.dumps({k: live.get(k) for k in ("seq", "run", "generation")}) + "\n")
        SEQ_FILE.write_text(f"{(live.get('seq') or 0) + 1}\n")
        RUN_FILE.write_text(f"manual-{uuid.uuid4().hex[:12]}\n")
    return json.loads(BASE_FILE.read_text()), int(SEQ_FILE.read_text()), RUN_FILE.read_text().strip()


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
        client.put_object(Bucket=bucket, Key=key, Body=(json.dumps(doc, indent=1) + "\n").encode(),
                          ContentType="application/json", **cond)
    except Exception as exc:  # noqa: BLE001 - botocore ClientError
        if getattr(exc, "response", {}).get("Error", {}).get("Code") == "PreconditionFailed":
            sys.exit("another run replaced sync/state.json meanwhile; this run's state is not used")
        raise


if __name__ == "__main__":
    raise SystemExit(main())
