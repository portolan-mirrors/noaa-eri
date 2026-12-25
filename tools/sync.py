#!/usr/bin/env python3
"""Find new, replaced, unprobed or unhashed tiles; rebuild when there are any.

NOAA adds an event folder after each response flight and otherwise leaves
the bucket alone ("Manually when needed", the AWS registry's update
frequency). The change signal is cheap:

1. List the bucket anonymously (about 850,000 objects, a few minutes).
2. Fetch the sync state the published catalog was built from, kept outside
   the catalog in the mirror's bucket under sync/: the listing, the header
   probes and the checksums.
3. Work exists when the listing differs on (key, size, ETag), when a tile
   has no successful probe, or when a tile has no sha256 yet. With none, it
   writes changed=false to $GITHUB_OUTPUT and stops: nothing is rebuilt or
   published.

Otherwise it probes the new tiles, hashes as many unhashed tiles as the
budget allows (--hash-budget-gb, --hash-minutes; the rest wait for the next
run), rebuilds every event's items (seconds), rebuilds the overview and
thumbnail only of events whose tiles changed (overview.py --skip-published
compares with the signature on the tracked collection.json), reassembles the
tree, writes the new state files to work/sync/, and writes changed=true.

Publishing is separate (tools/publish.py, then tools/publish_state.py), so a
failed build never reaches the bucket. publish.py uploads only files whose
bytes changed: the new event's tree and the files that list it.

Run: .venv/bin/python tools/sync.py [--force] [--hash-budget-gb N] [--hash-minutes M]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path

import duckdb

import places
from eri_common import (CATALOG, CHECKSUM_DIR, EVENTS_FILE, ITEMS_DIR, LISTING, PROBE_DIR, ROOT, STATE_BASE, UPSTREAM_INDEX,
                        UPSTREAM_INDEX_URL, WORK, probe_source, tile_parts)

TOOLS = Path(__file__).resolve().parent
SYNC = WORK / "sync"
PREVIOUS = SYNC / "previous-listing.parquet"
DIFF = SYNC / "diff.json"
# The names the state files are fetched to: inside the globs probe.py,
# hash_assets.py and build_items.py read.
PROBE_STATE = PROBE_DIR / "shard-0-state.parquet"
CHECKSUM_STATE = CHECKSUM_DIR / "shard-0-state.parquet"
PREVIOUS_EVENTS = SYNC / "previous-events.json"
# sync/state.json, the manifest: which run wrote the state, whether a
# publish is pending, and where each state file is. The files themselves are
# immutable, under sync/runs/<seq>-<run>/ (tools/publish_state.py).
MANIFEST = SYNC / "state.json"
# The manifest this run started from, and this run's number and id.
BASE_FILE = SYNC / "run-base.json"
SEQ_FILE = SYNC / "run-seq"
RUN_FILE = SYNC / "run-id"
STATE_FILES = {"listing.parquet": PREVIOUS, "probe.parquet": PROBE_STATE, "checksums.parquet": CHECKSUM_STATE,
               "events.json": PREVIOUS_EVENTS}
# What publish_state.py uploads, as written by compact_state().
OUT = {"listing.parquet": LISTING, "probe.parquet": SYNC / "probe.parquet",
       "checksums.parquet": SYNC / "checksums.parquet", "events.json": SYNC / "events.json"}
# Facts about NOAA's files, keyed by (key, ETag): safe to upload even when
# the catalog was not rebuilt, so a run that stops keeps its probe work.
PROGRESS = ["probe.parquet", "checksums.parquet"]


def run(script: str, *args: str, ok: tuple[int, ...] = (0,)) -> int:
    print(f"\n--- {script} {' '.join(args)}", flush=True)
    code = subprocess.run([sys.executable, str(TOOLS / script), *args], cwd=ROOT).returncode
    if code not in ok:
        sys.exit(f"{script} exited {code}")
    return code


def fetch(url: str, path: Path) -> bool:
    """Download url to path. False on 404 (no state yet), after removing any
    older local copy, so a reused workspace never diffs against stale state."""
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(url, timeout=300) as resp:
            tmp = path.with_suffix(path.suffix + ".tmp")
            tmp.write_bytes(resp.read())
            tmp.replace(path)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            path.unlink(missing_ok=True)
            return False
        raise
    return True


def tiles(path: Path) -> dict[str, tuple[int, str]]:
    rows = duckdb.sql(f"select key, size, etag from '{path}'").fetchall()
    return {k: (s, e) for k, s, e in rows}


def diff(old: dict, new: dict) -> dict:
    added = sorted(new.keys() - old.keys())
    removed = sorted(old.keys() - new.keys())
    changed = sorted(k for k in new.keys() & old.keys() if new[k] != old[k])
    return {"added": len(added), "removed": len(removed), "changed": len(changed),
            "sample_added": added[:50], "sample_removed": removed[:50], "sample_changed": changed[:50]}


def backlog(con) -> tuple[int, int]:
    """Tiles in the listing with no successful probe, and with no sha256, for their ETag."""
    tile_keys = [(k, e) for k, e in con.sql(f"select key, etag from '{LISTING}'").fetchall() if tile_parts(k)]
    con.execute("create or replace temp table tiles (key varchar, etag varchar)")
    con.executemany("insert into tiles values (?, ?)", tile_keys)

    def missing(directory: Path, source: str, ok: str) -> int:
        if not any(directory.glob("*.parquet")):
            return len(tile_keys)
        return con.sql(f"""select count(*) from tiles t where not exists (
            select 1 from {source} s where s.key = t.key and s.etag = t.etag and {ok})""").fetchall()[0][0]

    unprobed = missing(PROBE_DIR, probe_source(con, PROBE_DIR) if any(PROBE_DIR.glob("*.parquet")) else "",
                       "s.error is null and s.mask is not null")
    unhashed = missing(CHECKSUM_DIR, f"read_parquet('{CHECKSUM_DIR}/*.parquet', union_by_name = true)",
                       "s.sha256 is not null")
    return unprobed, unhashed


def compact_state(con) -> None:
    """One probe file and one checksum file, for the keys still listed."""
    SYNC.mkdir(parents=True, exist_ok=True)
    con.execute(f"create or replace temp view listed as select key, etag from '{LISTING}'")
    con.execute(f"""copy (
        select p.* exclude (filename) from {probe_source(con, PROBE_DIR)} p
        join listed using (key, etag)
        qualify row_number() over (partition by key, etag
                                   order by (error is null and mask is not null) desc, filename desc) = 1
        order by key) to '{OUT['probe.parquet']}' (format parquet, compression zstd)""")
    if not any(CHECKSUM_DIR.glob("*.parquet")):
        # Nothing hashed yet (--hash-budget-gb 0 and no state): an empty file.
        con.execute(f"""copy (select null::varchar key, null::varchar etag, null::bigint size,
            null::varchar sha256, null::varchar error where false)
            to '{OUT['checksums.parquet']}' (format parquet)""")
        return
    # Successes once each; failures kept (they order the retries) only for
    # tiles that have no success.
    con.execute(f"""copy (
        with s as (select key, etag, size, sha256, error
                   from read_parquet('{CHECKSUM_DIR}/*.parquet', union_by_name = true)
                   join listed using (key, etag)),
        ok as (select * from s where sha256 is not null
               qualify row_number() over (partition by key, etag) = 1)
        select * from ok
        union all
        select * from s where sha256 is null and not exists (
            select 1 from ok where ok.key = s.key and ok.etag = s.etag)
        order by key) to '{OUT['checksums.parquet']}' (format parquet, compression zstd)""")


def known_events() -> set[str]:
    """NOAA folders of the tracked collections and of the last publication
    (sync/events.json), which also holds events a failed commit left out
    of git."""
    known = {json.loads(p.read_text()).get("eri:prefix")
             for p in CATALOG.glob("[0-9][0-9][0-9][0-9]/*/collection.json")}
    if PREVIOUS_EVENTS.exists():
        known |= set(json.loads(PREVIOUS_EVENTS.read_text()))
    known |= set(pending().get("events", []))
    return known


def pending() -> dict:
    """The fetched manifest when it says a rebuild is pending, else {}."""
    if not MANIFEST.exists():
        return {}
    doc = json.loads(MANIFEST.read_text())
    return doc if doc.get("pending") else {}


def fetch_state() -> bool:
    """The manifest and the state files it names, into work/. Records the
    manifest as this run's base, and this run's number (one more) and id.
    False when there is no state yet."""
    SYNC.mkdir(parents=True, exist_ok=True)
    had = fetch(f"{STATE_BASE}/state.json", MANIFEST)
    manifest = json.loads(MANIFEST.read_text()) if had else {}
    files = manifest.get("files", {})
    for name, path in STATE_FILES.items():
        if files.get(name):
            had &= fetch(f"{STATE_BASE}/{files[name]}", path)
        else:
            path.unlink(missing_ok=True)
            had = False
    base = {k: manifest.get(k) for k in ("seq", "run", "generation", "rev")}
    BASE_FILE.write_text(json.dumps(base) + "\n")
    SEQ_FILE.write_text(f"{(base['seq'] or 0) + 1}\n")
    RUN_FILE.write_text(f"{os.environ.get('GITHUB_RUN_ID') or 'local-' + uuid.uuid4().hex[:12]}\n")
    return had


def vanished_events(listing: dict) -> list[str]:
    """Known events whose NOAA folder has no tile left in the listing, except
    those a maintainer removed (exclude in tools/events.json)."""
    prefixes = {parts[0] for k in listing if (parts := tile_parts(k))}
    excluded = {k for k, v in json.loads(EVENTS_FILE.read_text()).items() if v.get("exclude")}
    return sorted(known_events() - prefixes - excluded)


def write_events(path: Path) -> None:
    """The NOAA folders of the collections in the rebuilt tree."""
    events = sorted(json.loads(p.read_text())["eri:prefix"]
                    for p in CATALOG.glob("[0-9][0-9][0-9][0-9]/*/collection.json"))
    path.write_text(json.dumps(events, indent=1) + "\n")


def output(**values: str) -> None:
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        with open(path, "a") as fh:
            for k, v in values.items():
                fh.write(f"{k}={v}\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--force", action="store_true", help="rebuild even with no work")
    ap.add_argument("--hash-budget-gb", type=float, default=300,
                    help="hash at most about this many GB of tiles this run (0: none)")
    ap.add_argument("--hash-minutes", type=float, default=150, help="stop hashing after this long")
    ap.add_argument("--probe-minutes", type=float, default=60, help="stop probing after this long")
    ap.add_argument("--compact-state-only", action="store_true",
                    help="only write work/sync/ from the current work/ (for publishing a build by hand)")
    args = ap.parse_args()
    if args.compact_state_only:
        # A new by-hand publish: publish_state.py --mark-pending takes its
        # base, a fresh number and an id from the live manifest.
        for path in (BASE_FILE, SEQ_FILE, RUN_FILE):
            path.unlink(missing_ok=True)
        compact_state(duckdb.connect())
        write_events(OUT["events.json"])
        print(f"state written to {SYNC}; upload it with tools/publish_state.py after the catalog")
        return 0

    # The boundaries the READMEs' "Where" counts use: fail now, not after probing and hashing.
    places.ne_zip()
    run("list_bucket.py")
    had_state = fetch_state()
    new = tiles(LISTING)
    report = diff(tiles(PREVIOUS), new) if PREVIOUS.exists() else {
        "added": len(new), "removed": 0, "changed": 0, "note": "no listing state in the bucket yet"}
    con = duckdb.connect()
    unprobed, unhashed = backlog(con)
    report.update(unprobed=unprobed, unhashed=unhashed, had_state=had_state)
    moved = report["added"] + report["removed"] + report["changed"]
    print(f"\nlisting diff: {report['added']} added, {report['removed']} removed, {report['changed']} changed; "
          f"{unprobed:,} tiles unprobed, {unhashed:,} unhashed")
    SYNC.mkdir(parents=True, exist_ok=True)
    # Pending: an earlier run published (or kept progress) without
    # committing and advancing the state; rebuild so git catches up.
    report["pending"] = bool(pending())
    if not (moved or unprobed or (unhashed and args.hash_budget_gb > 0) or args.force or report["pending"]):
        DIFF.write_text(json.dumps(report, indent=1) + "\n")
        print("unchanged: nothing to rebuild")
        output(changed="false")
        return 0

    vanished = vanished_events(new)
    if vanished:
        # The commit job adds files and never deletes them, so a removed
        # event is a maintainer's call: delete its directory in a pull request.
        sys.exit(f"NOAA's bucket no longer holds these published events: {', '.join(vanished)}. "
                 "To remove one, set \"exclude\": true for it in tools/events.json and delete its "
                 "directory under catalog/ in a pull request, then rerun.")
    if not fetch(UPSTREAM_INDEX_URL, UPSTREAM_INDEX):
        sys.exit(f"NOAA's index {UPSTREAM_INDEX_URL} is missing; the dates come from it")
    if unprobed:
        run("probe.py", "--workers", "24", "--max-minutes", str(args.probe_minutes), ok=(0, 1, 3))
    if unhashed and args.hash_budget_gb > 0:
        run("hash_assets.py", "--workers", "16", "--budget-gb", str(args.hash_budget_gb),
            "--max-minutes", str(args.hash_minutes), ok=(0, 1, 3))
    run("build_items.py")
    # build_items.py writes no event with a tile still unprobed. Publishing
    # without it would drop it from the year and root links, so stop: the
    # next run probes on (the state is not advanced).
    incomplete = json.loads((ITEMS_DIR / "report.json").read_text()).get("incomplete_events") or {}
    if incomplete:
        # Keep the probe and checksum work (the workflow uploads PROGRESS
        # only), and publish nothing. Unprobed tiles resolve themselves on
        # later runs; an event with no usable tile needs a maintainer, so
        # the workflow fails on it (blocked) after keeping the progress.
        compact_state(con)
        report["incomplete_events"] = incomplete
        DIFF.write_text(json.dumps(report, indent=1) + "\n")
        blocked = sorted(e for e, why in incomplete.items() if any(r.startswith("no usable tile") for r in why))
        print(f"\nnot published: {json.dumps(incomplete)}; the probe and checksum progress is kept")
        output(changed="false", progress="true", blocked="true" if blocked else "false")
        return 0
    # --force does not reach overview.py: an overview is rebuilt only when
    # its tiles signature changes (bump RENDERER there to redraw them all).
    run("overview.py", "--skip-published")
    run("thumbnail.py", ok=(0, 2))  # 2: a failed coverage gate keeps the old image, or none
    run("assemble.py")
    compact_state(con)
    write_events(OUT["events.json"])
    report["unprobed_after"], report["unhashed_after"] = backlog(con)
    DIFF.write_text(json.dumps(report, indent=1) + "\n")
    output(changed="true")
    print("\nrebuilt; publish with tools/publish.py, then tools/publish_state.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
