#!/usr/bin/env python3
"""Upload the sync state the published catalog was built from.

The state lives outside the published catalog, under <write_prefix>/sync/:

- state.json, the manifest: the number and id of the run that wrote it, a
  generation id fixed when the state was first created, whether a publish
  is pending (with the events it publishes), and the path of each file.
- runs/<seq>-<run>-<attempt>/: the files one upload wrote, never overwritten:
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

Every manifest write bumps its revision. A pending mark or a progress
upload must find exactly the manifest its run started from (tools/sync.py
saved its number, id, generation and revision in work/sync/run-base.json),
or its own earlier write, and no other run's live publish claim: a pending
mark is a claim, a lock held from before the catalog upload until the full
state upload, and taken over only after CLAIM_SECONDS or with --take-over.
The full upload must find its own run's claim; a progress upload's pending
state is not a claim. Anything else uploads nothing and fails. The first state ever needs --init; without it an
absent manifest is refused, so deleting sync/state.json cannot let an old
job in. Never delete state.json.

Run: .venv/bin/python tools/publish_state.py [--via-proxy] [--mark-pending | --progress-only] [--init] --confirm
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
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
    parser.add_argument("--take-over", action="store_true",
                        help="mark pending over another run's live publish claim (only if that run is dead)")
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
    mode = "mark" if args.mark_pending else "progress" if args.progress_only else "full"
    why = refused(live, base, seq, run, mode, args.take_over, time.time())
    if why:
        sys.exit(f"{why}; nothing uploaded")

    files = dict(live.get("files", {}))
    # A fresh directory per attempt: no object a manifest names is ever
    # written twice, even by a retry of the same run.
    run_dir = f"runs/{seq}-{run}-{uuid.uuid4().hex[:8]}"
    for name in names:
        kind = "application/json" if name.endswith(".json") else "application/vnd.apache.parquet"
        client.upload_file(str(OUT[name]), bucket, f"{prefix}/sync/{run_dir}/{name}",
                           ExtraArgs={"ContentType": kind})
        files[name] = f"{run_dir}/{name}"
    if mode == "full":
        manifest = {"pending": False, "claim": None, "claimed_at": None, "events": []}
    else:
        # Keep the events of a live pending state: a publish not yet
        # committed may have added some.
        events = set(live.get("events", [])) if live.get("pending") else set()
        if mode == "mark" and OUT["events.json"].exists():
            events |= set(json.loads(OUT["events.json"].read_text()))
        # claim "publish": this run is about to write the catalog, and only
        # its full upload may clear pending. "progress": saved probe work,
        # which no full upload can clear without a publish of its own.
        manifest = {"pending": True, "claim": "publish" if mode == "mark" else "progress",
                    "claimed_at": int(time.time()), "claimed_by": "workflow" if in_workflow() else "hand",
                    "events": sorted(events)}
    manifest.update(seq=seq, run=run, rev=(live.get("rev") or 0) + 1,
                    generation=live.get("generation") or uuid.uuid4().hex, files=files)
    put_json(client, bucket, key, manifest, etag)
    print(f"state {'marked pending' if mode == 'mark' else 'uploaded'}: run {run} #{seq}, revision {manifest['rev']}")
    return 0


# A workflow run's publish claim older than this is abandoned: GitHub stops
# the sync job after 330 minutes, so its publish.py cannot still be writing.
# A by-hand claim has no such bound and never expires: only --take-over
# (a maintainer who knows that publish stopped) replaces it.
CLAIM_SECONDS = 6 * 3600


def in_workflow() -> bool:
    return os.environ.get("GITHUB_ACTIONS") == "true"


def refused(live: dict, base: dict, seq: int, run: str, mode: str, take_over: bool, now: float) -> str | None:
    """Why this run may not replace the manifest, or None.

    own: the live manifest is this run's last write (same number and id;
    ids are a GITHUB_RUN_ID or random, so no other run has them).

    - full: needs this run's own publish claim ("mark").
    - mark, progress: a retry of this run's own write, or exactly the
      manifest the run started from (number, id, generation and revision,
      which every write bumps), so nothing replaced it meanwhile. And no
      other run's publish claim may be live (a workflow claim younger than
      CLAIM_SECONDS, or any by-hand claim), unless --take-over: that run may
      still be writing the catalog. A
      rerun attempt of the same workflow run has the same id, so it may
      reclaim its own run's claim."""
    who = f"run {live.get('run')} #{live.get('seq')} rev {live.get('rev')}"
    own = live.get("seq") == seq and live.get("run") == run
    if mode == "full":
        if own and live.get("pending") and live.get("claim") == "publish":
            return None
        return f"the live state is {who}, not this run's publish claim ({run} #{seq})"
    if own:
        return None
    key = ("seq", "run", "generation", "rev")
    if tuple(live.get(k) for k in key) != tuple(base.get(k) for k in key):
        return f"the live state is {who}; this run ({run} #{seq}) started from rev {base.get('rev')}"
    if live.get("pending") and live.get("claim") == "publish" and live.get("run") != run and not take_over:
        age = now - (live.get("claimed_at") or 0)
        if live.get("claimed_by") != "workflow":
            return (f"{who} holds a by-hand publish claim ({int(age / 60)} min old), which never expires; "
                    "if that publish has stopped, pass --take-over")
        if age < CLAIM_SECONDS:
            return (f"{who} claimed a publish {int(age / 60)} min ago and may still be writing the catalog; "
                    "wait for it, or pass --take-over if it is dead")
    return None


def identity(live: dict) -> tuple[dict, int, str]:
    """This run's base manifest, number and id. tools/sync.py writes them
    when it fetches the state. A by-hand publish (tools/sync.py
    --compact-state-only clears them) takes the live manifest as its base,
    the next number and a random id at --mark-pending, and keeps them for
    its later uploads."""
    if not (BASE_FILE.exists() and SEQ_FILE.exists() and RUN_FILE.exists()):
        BASE_FILE.parent.mkdir(parents=True, exist_ok=True)
        BASE_FILE.write_text(json.dumps({k: live.get(k) for k in ("seq", "run", "generation", "rev")}) + "\n")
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
