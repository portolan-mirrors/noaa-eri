#!/usr/bin/env python3
"""Offline tests of the bucket tools: listing, sharding, caches, hashing.

No network: S3 and HTTP are replaced with fakes, and the caches live in a
temporary directory.

Run: .venv/bin/python tests/test_tools.py
"""
from __future__ import annotations

import hashlib
import sys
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
    check(eri_common.event_id("2024_Hurricane_Helene") == "2024-hurricane-helene", "event id")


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
            ("E/f/failed.tif", 10, "e3"), ("E/f/new.tif", 10, "e4"), ("E/f/f.tif", 10, "x"),
            ("E/f/raw/frame.tif", 10, "e5"),
        ])
        pq.write_table(pa.table({
            "key": ["E/f/done.tif", "E/f/changed.tif", "E/f/failed.tif"], "etag": ["e1", "e2old", "e3"],
            "size": pa.array([10, 10, 10], pa.int64()), "sha256": ["ab", "cd", None],
            "error": [None, None, "http 503"]}), sums / "shard-1.parquet")
        hash_assets.LISTING, hash_assets.CHECKSUM_DIR = listing, sums
        todo = [t[0] for t in hash_assets.pending(0, 1)]
        check("E/f/done.tif" not in todo, "a hashed tile with the same ETag is skipped")
        check("E/f/changed.tif" in todo, "a tile whose ETag changed is hashed again")
        check("E/f/raw/frame.tif" not in todo and "E/f/f.tif" not in todo, "non-tiles are never hashed")
        check(todo[-1] == "E/f/failed.tif", "a failed tile goes after the untried ones")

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
    hash_assets.time.sleep = lambda _s: None
    r = hash_assets.digest(("k", 1000, "etag"))
    check(r[3] is None and "listing says 1000" in r[4], "a short read is a failure, not a checksum")


def test_probe_pending() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        listing = tmp / "listing.parquet"
        pdir = tmp / "probe"
        pdir.mkdir()
        write_listing(listing, [("E/f/a.tif", 1, "1"), ("E/f/b.tif", 1, "2"), ("E/f/c.tif", 1, "3")])
        rows = [dict({k: None for k in probe.FIELDS}, key="E/f/a.tif", etag="1"),
                dict({k: None for k in probe.FIELDS}, key="E/f/b.tif", etag="2", error="boom")]
        pq.write_table(pa.table({k: pa.array([r[k] for r in rows], t) for k, t in probe.FIELDS.items()}),
                       pdir / "shard-1.parquet")
        probe.LISTING, probe.PROBE_DIR = listing, pdir
        todo = [t[0] for t in probe.pending(None)]
        check(todo == ["E/f/b.tif", "E/f/c.tif"], "probe retries failures and skips successes")


def main() -> int:
    test_tile_rule()
    test_shards()
    test_list_bucket()
    test_hash_pending_and_digest()
    test_probe_pending()
    if failures:
        print(f"\n{len(failures)} failed")
        return 1
    print("\nall tool tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
