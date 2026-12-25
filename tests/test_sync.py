#!/usr/bin/env python3
"""Offline tests of the sync's decisions: what counts as work, and the state.

tools/sync.py is run with its network calls replaced: list_bucket.py and the
state downloads are stubbed with files in a temporary work directory, and
the rebuild scripts are recorded instead of run.

Run: .venv/bin/python tests/test_sync.py
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

failures: list[str] = []


def check(cond: bool, what: str) -> None:
    print(("ok    " if cond else "FAIL  ") + what)
    if not cond:
        failures.append(what)


def listing(path: Path, rows: list[tuple]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.table({
        "key": [r[0] for r in rows], "size": pa.array([r[1] for r in rows], pa.int64()),
        "etag": [r[2] for r in rows],
        "last_modified": pa.array([datetime(2026, 1, 1, tzinfo=timezone.utc)] * len(rows),
                                  pa.timestamp("us", tz="UTC")),
    }), path)


def probes(path: Path, rows: list[tuple], with_mask: bool = True) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    cols = {"key": [r[0] for r in rows], "etag": [r[1] for r in rows],
            "error": pa.array([None] * len(rows), pa.string())}
    if with_mask:
        cols["mask"] = ["alpha"] * len(rows)
    pq.write_table(pa.table(cols), path)


def sums(path: Path, rows: list[tuple]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.table({"key": [r[0] for r in rows], "etag": [r[1] for r in rows],
                             "size": pa.array([1] * len(rows), pa.int64()),
                             "sha256": [r[2] for r in rows],
                             "error": pa.array([None if r[2] else "boom" for r in rows], pa.string())}), path)


def fresh(tmp: Path):
    """sync and eri_common re-imported against a temporary work directory."""
    os.environ["ERI_WORK"] = str(tmp / "work")
    import eri_common
    import sync
    importlib.reload(eri_common)
    importlib.reload(sync)
    sync.CATALOG = tmp / "catalog"
    return sync


TILES = [("E_2020/f/a.tif", 1, "1"), ("E_2020/f/b.tif", 1, "2")]


def scenario(tmp: Path, *, state_listing, state_probes, state_sums, force=False, vanished=False,
             incomplete=None):
    """Run sync.main() with stubbed downloads and scripts. Returns (exit, scripts run, outputs)."""
    sync = fresh(tmp)
    ran: list[str] = []
    out: dict[str, str] = {}
    remote = tmp / "remote"
    listing(remote / "listing.parquet", state_listing)
    if state_probes is not None:
        probes(remote / "probe.parquet", state_probes)
    if state_sums is not None:
        sums(remote / "checksums.parquet", state_sums)
    # The manifest names each file; a test may have written pending flags.
    man = remote / "state.json"
    doc = json.loads(man.read_text()) if man.exists() else {"seq": 4, "run": "r4", "generation": "g"}
    doc["files"] = {n: f"runs/4-r4/{n}" for n in ("listing.parquet", "probe.parquet", "checksums.parquet")
                    if (remote / n).exists()}
    man.write_text(json.dumps(doc))
    if vanished:
        coll = sync.CATALOG / "2019" / "gone-2019"
        coll.mkdir(parents=True)
        (coll / "collection.json").write_text(json.dumps({"eri:prefix": "2019_Gone"}))

    def run(script, *args, ok=(0,)):
        ran.append(script)
        if script == "list_bucket.py":
            listing(sync.LISTING, TILES)
        if script == "build_items.py":
            sync.ITEMS_DIR.mkdir(parents=True, exist_ok=True)
            (sync.ITEMS_DIR / "report.json").write_text(json.dumps({"incomplete_events": incomplete}))
        return 0

    def fetch(url, path):
        src = remote / url.rsplit("/", 1)[-1]
        if url.endswith("noaa_eri_stac.parquet"):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"x")
            return True
        if not src.exists():
            path.unlink(missing_ok=True)
            return False
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(src.read_bytes())
        return True

    sync.run, sync.fetch = run, fetch
    sync.places.ne_zip = lambda: None  # offline: no boundaries download
    sync.output = lambda **kw: out.update(kw)
    sys.argv = ["sync.py"] + (["--force"] if force else [])
    try:
        code = sync.main()
    except SystemExit as exc:
        code = exc.code
    return code, ran, out, sync


def main() -> int:
    hashed = [("E_2020/f/a.tif", "1", "aa"), ("E_2020/f/b.tif", "2", "bb")]
    probed = [("E_2020/f/a.tif", "1"), ("E_2020/f/b.tif", "2")]
    with tempfile.TemporaryDirectory() as tmp:
        code, ran, out, sync = scenario(Path(tmp), state_listing=TILES, state_probes=probed, state_sums=hashed)
        check(out.get("changed") == "false" and ran == ["list_bucket.py"],
              "same listing, all probed and hashed: nothing runs, changed=false")
        check(json.loads(sync.BASE_FILE.read_text()) == {"seq": 4, "run": "r4", "generation": "g", "rev": None}
              and sync.SEQ_FILE.read_text().strip() == "5",
              "the run records the manifest it started from and takes the next number")
    with tempfile.TemporaryDirectory() as tmp:
        code, ran, out, _ = scenario(Path(tmp), state_listing=TILES, state_probes=probed, state_sums=hashed,
                                     force=True)
        check(out.get("changed") == "true" and "assemble.py" in ran, "--force rebuilds")
    with tempfile.TemporaryDirectory() as tmp:
        code, ran, out, sync = scenario(Path(tmp), state_listing=TILES[:1], state_probes=probed[:1],
                                        state_sums=hashed[:1])
        check(out.get("changed") == "true" and "probe.py" in ran and "hash_assets.py" in ran,
              "a new tile is probed and hashed")
        check(ran.index("build_items.py") < ran.index("overview.py") < ran.index("thumbnail.py")
              < ran.index("assemble.py"), "the rebuild runs in order: items, overview, thumbnail, tree")
        diff = json.loads(sync.DIFF.read_text())
        check(diff["added"] == 1 and diff["unprobed"] == 1, "diff.json records the added, unprobed tile")
        state = pq.read_table(sync.OUT["checksums.parquet"]).to_pylist()
        check([r["key"] for r in state] == ["E_2020/f/a.tif"], "the checksum state keeps the listed, hashed tile")
    with tempfile.TemporaryDirectory() as tmp:
        remote = Path(tmp) / "remote"
        remote.mkdir()
        (remote / "state.json").write_text(json.dumps({"pending": True, "events": [], "seq": 4, "run": "r4"}))
        code, ran, out, _ = scenario(Path(tmp), state_listing=TILES, state_probes=probed, state_sums=hashed)
        check(out.get("changed") == "true" and "assemble.py" in ran,
              "a pending publish (not committed) rebuilds with nothing new upstream")
    with tempfile.TemporaryDirectory() as tmp:
        remote = Path(tmp) / "remote"
        remote.mkdir()
        (remote / "state.json").write_text(json.dumps({"pending": False, "events": [], "seq": 4, "run": "r4"}))
        code, ran, out, _ = scenario(Path(tmp), state_listing=TILES, state_probes=probed, state_sums=hashed)
        check(out.get("changed") == "false", "a cleared pending flag leaves the fast path")
    with tempfile.TemporaryDirectory() as tmp:
        code, ran, out, _ = scenario(Path(tmp), state_listing=TILES, state_probes=probed, state_sums=None)
        check(out.get("changed") == "true" and "hash_assets.py" in ran and "probe.py" not in ran,
              "no checksum state: hashing is work, probing is not")
    with tempfile.TemporaryDirectory() as tmp:
        sync = fresh(Path(tmp))
        probes(sync.PROBE_STATE, probed, with_mask=False)
        import duckdb
        listing(sync.LISTING, TILES)
        unprobed, _ = sync.backlog(duckdb.connect())
        check(unprobed == 2, "probe rows from before the mask field count as unprobed (no mask column at all)")
    with tempfile.TemporaryDirectory() as tmp:
        code, ran, out, _ = scenario(Path(tmp), state_listing=TILES, state_probes=probed, state_sums=hashed,
                                     force=True, vanished=True)
        check(code not in (0, None) and "assemble.py" not in ran and "changed" not in out,
              "a tracked event gone from the bucket stops the sync before any rebuild")
    with tempfile.TemporaryDirectory() as tmp:
        code, ran, out, sync = scenario(Path(tmp), state_listing=TILES[:1], state_probes=probed[:1],
                                        state_sums=hashed[:1], incomplete={"e-2020": ["unprobed tiles"]})
        check(code in (0, None) and "assemble.py" not in ran and out.get("changed") == "false"
              and out.get("progress") == "true", "an event with unprobed tiles: nothing assembled or published, "
              "and the probe progress is kept")
        check(sync.OUT["probe.parquet"].exists(), "the kept progress is compacted for upload")
        check(out.get("blocked") == "false", "unprobed tiles alone do not fail the run")
    with tempfile.TemporaryDirectory() as tmp:
        code, ran, out, _ = scenario(Path(tmp), state_listing=TILES, state_probes=probed, state_sums=hashed,
                                     force=True, incomplete={"E_2020": ["no usable tile: every tile lacks"]})
        check(out.get("progress") == "true" and out.get("blocked") == "true" and "assemble.py" not in ran,
              "an event with no usable tile is blocked: progress kept, the workflow fails")
    with tempfile.TemporaryDirectory() as tmp:
        sync = fresh(Path(tmp))
        sync.SYNC.mkdir(parents=True)
        sync.PREVIOUS_EVENTS.write_text(json.dumps(["E_2020", "2019_Uncommitted"]))
        check(sync.vanished_events({"E_2020/f/a.tif": 1}) == ["2019_Uncommitted"],
              "an event published but never committed counts as known: its removal stops the sync")
        check(sync.vanished_events({"E_2020/f/a.tif": 1, "2019_Uncommitted/f/x.tif": 1}) == [],
              "no known event gone: nothing stops")
    with tempfile.TemporaryDirectory() as tmp:
        sync = fresh(Path(tmp))
        stale = sync.PREVIOUS
        stale.parent.mkdir(parents=True, exist_ok=True)
        stale.write_bytes(b"stale")
        sync.urllib.request.urlopen = _raise_404
        check(sync.fetch("https://example.invalid/sync/listing.parquet", stale) is False and not stale.exists(),
              "a 404 for the state removes the stale local copy")
    if failures:
        print(f"\n{len(failures)} failed")
        return 1
    print("\nall sync tests passed")
    return 0


def _raise_404(*_a, **_kw):
    import urllib.error
    raise urllib.error.HTTPError("https://example.invalid", 404, "Not Found", {}, None)


if __name__ == "__main__":
    raise SystemExit(main())
