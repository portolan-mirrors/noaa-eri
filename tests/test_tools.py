#!/usr/bin/env python3
"""Offline tests of the bucket tools: listing, sharding, caches, hashing.

No network: S3 and HTTP are replaced with fakes, and the caches live in a
temporary directory.

Run: .venv/bin/python tests/test_tools.py
"""
from __future__ import annotations

import hashlib
import http.server
import os
import subprocess
import sys
import threading
import time
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import eri_common  # noqa: E402
import hash_assets  # noqa: E402
import list_bucket  # noqa: E402
import probe  # noqa: E402

failures: list[str] = []


def check(cond: bool, what: str) -> None:
    print(("ok    " if cond else "FAIL  ") + what)
    if not cond:
        failures.append(what)


def write_listing(path: Path, rows: list[tuple]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.table({
        "key": [r[0] for r in rows], "size": pa.array([r[1] for r in rows], pa.int64()),
        "etag": [r[2] for r in rows],
        "last_modified": pa.array([datetime(2026, 1, 1, tzinfo=timezone.utc)] * len(rows),
                                  pa.timestamp("us", tz="UTC")),
    }), path)


def test_tile_rule() -> None:
    tp = eri_common.tile_parts
    check(tp("2024_Hurricane_Helene/20240927a_RGB/20240927aC0850215w293600n.tif")
          == ("2024_Hurricane_Helene", "20240927a_RGB", "20240927aC0850215w293600n"), "a tile key parses")
    check(tp("2024_Hurricane_Milton/20241011a_RGB/20241011a_RGB.tif") is None, "the flight mosaic is not a tile")
    check(tp("2024_Hurricane_Helene/20240927a_RGB/raw/x.tif") is None, "raw frames are not tiles")
    check(tp("2024_Hurricane_Helene/20240927a_RGB/x.jpg") is None, "a JPEG is not a tile")
    check(eri_common.event_id("2024_Hurricane_Helene") == "hurricane-helene-2024", "event id")
    import places
    rows = [("Florida", "United States of America", 5), (places.OVER_WATER, "", 9),
            ("Central Abaco", "The Bahamas", 3), ("Georgia", "United States of America", 2)]
    check(places.countries(rows) == ["United States of America", "The Bahamas"],
          "places: countries by tiles, without the off-coastline count")
    places_download(places)
    check(eri_common.href("E/f/a#1 b.tif").endswith("/E/f/a%231%20b.tif"), "hrefs percent-encode the key")


def test_shards() -> None:
    keys = [f"2020_X/f/{i}.tif" for i in range(2000)]
    for mod in (probe, hash_assets):
        owners = [[s for s in range(7) if mod.in_shard(k, s, 7)] for k in keys]
        check(all(len(o) == 1 for o in owners), f"{mod.__name__}: every key is in exactly one of 7 shards")
    check(all(probe.in_shard(k, 3, 7) == hash_assets.in_shard(k, 3, 7) for k in keys),
          "probe and hash_assets shard alike")


def test_list_bucket() -> None:
    class Pager:
        def __init__(self, pages):
            self.pages = pages

        def paginate(self, **kw):
            return self.pages(kw)

    obj = lambda k: {"Key": k, "Size": 1, "ETag": '"e"', "LastModified": datetime(2026, 1, 1)}  # noqa: E731

    def pages(kw):
        if kw.get("Delimiter"):
            return [{"CommonPrefixes": [{"Prefix": "A/"}], "Contents": [obj("index.parquet")]},
                    {"CommonPrefixes": [{"Prefix": "B/"}]}]
        return [{"Contents": [obj(kw["Prefix"] + "1.tif")]}, {"Contents": [obj(kw["Prefix"] + "2.tif")]}]

    class S3:
        def get_paginator(self, _name):
            return Pager(pages)

    keys = [r[0] for r in list_bucket.list_all(S3())]
    check(keys == ["A/1.tif", "A/2.tif", "B/1.tif", "B/2.tif", "index.parquet"],
          "list_all keeps root objects and every page of every prefix")


def test_hash_pending_and_digest() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        listing = tmp / "listing.parquet"
        sums = tmp / "checksums"
        sums.mkdir()
        write_listing(listing, [
            ("E/f/done.tif", 10, "e1"), ("E/f/changed.tif", 10, "e2new"),
            ("E/f/a-failed-twice.tif", 10, "e6"),
            ("E/f/failed.tif", 10, "e3"), ("E/f/new.tif", 10, "e4"), ("E/f/f.tif", 10, "x"),
            ("E/f/raw/frame.tif", 10, "e5"),
        ])
        pq.write_table(pa.table({
            "key": ["E/f/done.tif", "E/f/changed.tif", "E/f/failed.tif"], "etag": ["e1", "e2old", "e3"],
            "size": pa.array([10, 10, 10], pa.int64()), "sha256": ["ab", "cd", None],
            "error": [None, None, "http 503"]}), sums / "shard-1.parquet")
        pq.write_table(pa.table({
            "key": ["E/f/a-failed-twice.tif"] * 2, "etag": ["e6"] * 2,
            "size": pa.array([10, 10], pa.int64()), "sha256": pa.array([None, None], pa.string()),
            "error": ["http 404", "http 404"]}), sums / "shard-2.parquet")
        hash_assets.LISTING, hash_assets.CHECKSUM_DIR = listing, sums
        todo = [t[0] for t in hash_assets.pending(0, 1)]
        check("E/f/done.tif" not in todo, "a hashed tile with the same ETag is skipped")
        check("E/f/changed.tif" in todo, "a tile whose ETag changed is hashed again")
        check("E/f/raw/frame.tif" not in todo and "E/f/f.tif" not in todo, "non-tiles are never hashed")
        check(todo[-2:] == ["E/f/failed.tif", "E/f/a-failed-twice.tif"],
              "failed tiles go after the untried ones, fewest failures first")

    body = b"x" * 1000

    class Resp:
        def __init__(self, status, data):
            self.status, self.data = status, data

        def stream(self, _n):
            yield self.data

        def release_conn(self):
            pass

    class Http:
        def __init__(self, status, data):
            self.r = Resp(status, data)

        def request(self, *a, **kw):
            check(kw["headers"]["If-Match"] == '"etag"', "the download is pinned to the listed ETag")
            return self.r

    hash_assets._http = Http(200, body)
    r = hash_assets.digest(("k", 1000, "etag"))
    check(r[3] == hashlib.sha256(body).hexdigest() and r[4] is None, "digest returns the sha256 of the bytes")
    hash_assets._http = Http(412, b"")
    r = hash_assets.digest(("k", 1000, "etag"))
    check(r[3] is None and "412" in r[4], "a replaced tile (412) is recorded as a failure")
    hash_assets._http = Http(200, body[:10])
    real_sleep = hash_assets.time.sleep  # the shared time module: restore it
    hash_assets.time.sleep = lambda _s: None
    try:
        r = hash_assets.digest(("k", 1000, "etag"))
    finally:
        hash_assets.time.sleep = real_sleep
    check(r[3] is None and "listing says 1000" in r[4], "a short read is a failure, not a checksum")


def test_probe_pending() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        listing = tmp / "listing.parquet"
        pdir = tmp / "probe"
        pdir.mkdir()
        write_listing(listing, [("E/f/a.tif", 1, "1"), ("E/f/b.tif", 1, "2"), ("E/f/c.tif", 1, "3")])
        rows = [dict({k: None for k in probe.FIELDS}, key="E/f/a.tif", etag="1", mask="alpha"),
                dict({k: None for k in probe.FIELDS}, key="E/f/c.tif", etag="3"),  # from before the mask field
                dict({k: None for k in probe.FIELDS}, key="E/f/b.tif", etag="2", error="boom")]
        pq.write_table(pa.table({k: pa.array([r[k] for r in rows], t) for k, t in probe.FIELDS.items()}),
                       pdir / "shard-1.parquet")
        probe.LISTING, probe.PROBE_DIR = listing, pdir
        todo = [t[0] for t in probe.pending(None)]
        check(todo == ["E/f/b.tif", "E/f/c.tif"],
              "probe retries failures and rows without a mask, and skips successes")


def test_hash_main_end_to_end() -> None:
    """Run hash_assets.py for real against a local server: once to the end,
    once stopped by --max-minutes while a tile is slow."""
    payload = {f"E/f/t{i}.tif": os.urandom(300 + i) for i in range(6)}
    slow = {"E/f/t5.tif"}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802 - http.server API
            key = self.path.lstrip("/")
            if key in slow and self.server.slow:
                time.sleep(30)
            body = payload[key]
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    srv.daemon_threads = True
    srv.slow = False
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            write_listing(work / "listing" / "objects.parquet",
                          [(k, len(v), "e") for k, v in payload.items()])
            env = dict(os.environ, ERI_WORK=str(work),
                       ERI_TILE_BASE=f"http://127.0.0.1:{srv.server_port}/")

            def run(*extra):
                return subprocess.run([sys.executable, str(ROOT / "tools" / "hash_assets.py"),
                                       "--workers", "2", *extra], env=env, capture_output=True,
                                      text=True, timeout=120)

            srv.slow = True
            t0 = time.time()
            r = run("--max-minutes", "0.1")
            check(r.returncode == 3 and time.time() - t0 < 25,
                  f"a time-limited run stops near its deadline with status 3 (got {r.returncode} in {time.time() - t0:.0f} s: {r.stdout[-300:]})")
            check("stopped at the time limit" in r.stdout and " 0 not reached" not in r.stdout,
                  "the time-limited run reports tiles not reached")
            srv.slow = False
            r = run()
            check(r.returncode == 0, f"the resumed run finishes with status 0 (got {r.returncode}: {r.stderr[-300:]})")
            hashed = [x for x in pq.read_table(work / "checksums").to_pylist() if x["sha256"]]
            got = {x["key"]: x["sha256"] for x in hashed}
            check(len(hashed) == len(payload), "no tile is hashed twice across the two runs")
            want = {k: hashlib.sha256(v).hexdigest() for k, v in payload.items()}
            check(got == want, "every tile ends with its sha256")
            check(not list((work / "checksums").glob("*.tmp")), "no temporary checkpoint files remain")
    finally:
        srv.shutdown()


def places_download(places) -> None:
    """ne_zip() retries a cut-off or truncated body and keeps only the pinned bytes (offline)."""
    import http.client
    good = b"pinned boundaries"
    saved = (places.NE_ZIP, places.NE_SHA256, places.NE_URLS, places.urllib.request.urlopen, places.time.sleep)

    class Body:
        def __init__(self, data, cut=False):
            self.data, self.cut = data, cut

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def read(self, n):
            if self.cut:
                raise http.client.IncompleteRead(b"x")
            data, self.data = self.data, b""
            return data

    calls = []
    answers = [Body(b"", cut=True), Body(b"truncated"), Body(good)]
    with tempfile.TemporaryDirectory() as tmp:
        try:
            places.NE_ZIP = Path(tmp) / "ne.zip"
            places.NE_SHA256 = hashlib.sha256(good).hexdigest()
            places.NE_URLS = ["https://example.invalid/a.zip"]
            places.time.sleep = lambda s: None
            places.urllib.request.urlopen = lambda url, timeout: (calls.append(url), answers.pop(0))[1]
            got = places.ne_zip().read_bytes()
        finally:
            (places.NE_ZIP, places.NE_SHA256, places.NE_URLS, places.urllib.request.urlopen,
             places.time.sleep) = saved
    check(got == good and len(calls) == 3, "places: a cut-off and a truncated download are retried")


def main() -> int:
    test_tile_rule()
    test_shards()
    test_list_bucket()
    test_hash_pending_and_digest()
    test_probe_pending()
    test_hash_main_end_to_end()
    if failures:
        print(f"\n{len(failures)} failed")
        return 1
    print("\nall tool tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
