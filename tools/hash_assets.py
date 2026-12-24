#!/usr/bin/env python3
"""Compute the sha256 of imagery tiles that have no checksum yet.

NOAA's ETags cannot serve as checksums: most tiles were uploaded in parts, so
their ETag is a hash of part hashes, not of the file. The only way to a real
file:checksum is to read every byte once. This script streams each tile over
HTTPS (anonymous, no copy is kept), hashes it, checks the byte count against
the listing, and records (key, etag, size, sha256) in
work/checksums/shard-*.parquet. A tile whose ETag changes is hashed again.

The work splits across machines with --shard I/N (a stable hash of the key
picks the shard) and stops after --budget-gb, so a scheduled job can hash a
large new event over several runs. Items of tiles not hashed yet carry
file:size and no file:checksum until a later run fills it in.

Run: .venv/bin/python tools/hash_assets.py [--workers 16] [--shard 0/1] [--budget-gb N]
"""
from __future__ import annotations

import argparse
import hashlib
import multiprocessing as mp
import time
import zlib

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

from eri_common import CHECKSUM_DIR, LISTING, href, tile_parts

_http = None


def digest(task: tuple[str, int, str]) -> tuple[str, str, int, str | None, str | None]:
    import urllib3

    global _http
    key, size, etag = task
    if _http is None:
        _http = urllib3.PoolManager(
            retries=urllib3.Retry(total=8, backoff_factor=2, status_forcelist=[500, 502, 503, 504]),
            timeout=urllib3.Timeout(connect=20, read=120))
    err = None
    for attempt in range(5):
        try:
            # If-Match pins the bytes to the listed ETag: a tile replaced
            # mid-run answers 412 instead of hashing the wrong version.
            r = _http.request("GET", href(key), preload_content=False,
                              headers={"If-Match": f'"{etag}"'})
            if r.status != 200:
                r.release_conn()
                return key, etag, size, None, f"http {r.status}"
            h, n = hashlib.sha256(), 0
            for chunk in r.stream(8 << 20):
                h.update(chunk)
                n += len(chunk)
            r.release_conn()
            if n != size:
                raise IOError(f"read {n} bytes, listing says {size}")
            return key, etag, size, h.hexdigest(), None
        except Exception as exc:  # noqa: BLE001 - retried, then recorded
            err = repr(exc)[:300]
            time.sleep(5 * (attempt + 1))
    return key, etag, size, None, err


def in_shard(key: str, shard: int, of: int) -> bool:
    return zlib.crc32(key.encode()) % of == shard


def pending(shard: int, of: int) -> list[tuple[str, int, str]]:
    con = duckdb.connect()
    rows = con.sql(f"select key, size, etag from '{LISTING}' order by key").fetchall()
    done = set()
    if any(CHECKSUM_DIR.glob("*.parquet")):
        done = set(con.sql(f"select key, etag from '{CHECKSUM_DIR}/*.parquet' "
                           "where sha256 is not null").fetchall())
    con.close()
    return [r for r in rows if tile_parts(r[0]) and (r[0], r[2]) not in done and in_shard(r[0], shard, of)]


def flush(rows: list[tuple]) -> None:
    if not rows:
        return
    CHECKSUM_DIR.mkdir(parents=True, exist_ok=True)
    cols = ["key", "etag", "size", "sha256", "error"]
    types = [pa.string(), pa.string(), pa.int64(), pa.string(), pa.string()]
    table = pa.table({c: pa.array([r[i] for r in rows], t) for i, (c, t) in enumerate(zip(cols, types))})
    pq.write_table(table, CHECKSUM_DIR / f"shard-{time.time_ns()}.parquet", compression="zstd")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--shard", default="0/1", help="I/N: hash only keys in shard I of N")
    ap.add_argument("--budget-gb", type=float, default=0, help="stop after about this many GB (0: no limit)")
    ap.add_argument("--max-minutes", type=float, default=0, help="stop cleanly after this long (0: no limit)")
    args = ap.parse_args()
    shard, of = (int(x) for x in args.shard.split("/"))
    todo = pending(shard, of)
    if args.budget_gb:
        kept, total = [], 0
        for t in todo:
            if total >= args.budget_gb * 1e9:
                break
            kept.append(t)
            total += t[1]
        todo = kept
    total = sum(t[1] for t in todo)
    print(f"{len(todo):,} tiles, {total / 1e12:.2f} TB to hash (shard {shard}/{of})", flush=True)
    rows, done_bytes, failed, t0 = [], 0, 0, time.time()
    deadline = t0 + args.max_minutes * 60 if args.max_minutes else None
    with mp.get_context("spawn").Pool(args.workers) as pool:
        for i, r in enumerate(pool.imap_unordered(digest, todo, chunksize=2), 1):
            rows.append(r)
            done_bytes += r[2]
            failed += r[3] is None
            if deadline and time.time() > deadline:
                print("time budget reached; stopping", flush=True)
                pool.terminate()
                break
            if len(rows) >= 1000:
                flush(rows)
                rows = []
                rate = done_bytes / (time.time() - t0)
                print(f"{i:,}/{len(todo):,} {done_bytes / 1e12:.2f} TB, {rate / 1e9:.2f} GB/s, "
                      f"{failed} failed", flush=True)
    flush(rows)
    print(f"done: {len(todo):,} hashed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
