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

Exit status: 0 all hashed, 1 some reads failed, 3 stopped at the budget or
the time limit with tiles left (a partial run; rerun to continue).

Run: .venv/bin/python tools/hash_assets.py [--workers 16] [--shard 0/1] [--budget-gb N] [--max-minutes M]
"""
from __future__ import annotations

import argparse
import hashlib
import multiprocessing as mp
import time
import zlib
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

from eri_common import CHECKSUM_DIR, LISTING, tile_url, tile_parts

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
            r = _http.request("GET", tile_url(key), preload_content=False,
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
    """Tiles of the shard with no sha256 for their current ETag.

    Tiles never attempted come first and tiles whose last attempt failed
    last, so a tile that keeps failing cannot use up every budgeted run.
    """
    con = duckdb.connect()
    rows = con.sql(f"select key, size, etag from '{LISTING}' order by key").fetchall()
    done: set = set()
    tried: dict = {}
    if any(CHECKSUM_DIR.glob("*.parquet")):
        state = con.sql(f"""select key, etag, sha256, filename
            from read_parquet('{CHECKSUM_DIR}/*.parquet', union_by_name = true, filename = true)""").fetchall()
        for k, e, h, fname in state:
            if h:
                done.add((k, e))
            else:
                # (failed attempts, newest attempt): shard names carry a time
                n, last = tried.get((k, e), (0, ""))
                tried[(k, e)] = (n + 1, max(last, Path(fname).name))
    con.close()
    todo = [r for r in rows if tile_parts(r[0]) and (r[0], r[2]) not in done and in_shard(r[0], shard, of)]
    # Untried tiles first; then retries, fewest failures and oldest attempt
    # first, so a tile that always fails cannot hold back the others.
    return sorted(todo, key=lambda r: (r[0], r[2]) in tried and (1, *tried[(r[0], r[2])]) or (0, 0, ""))


def flush(rows: list[tuple]) -> None:
    if not rows:
        return
    CHECKSUM_DIR.mkdir(parents=True, exist_ok=True)
    cols = ["key", "etag", "size", "sha256", "error"]
    types = [pa.string(), pa.string(), pa.int64(), pa.string(), pa.string()]
    table = pa.table({c: pa.array([r[i] for r in rows], t) for i, (c, t) in enumerate(zip(cols, types))})
    # Write beside the glob and rename, so an interrupted write never leaves a
    # truncated file that the next run would fail to read.
    final = CHECKSUM_DIR / f"shard-{time.time_ns()}.parquet"
    tmp = final.with_suffix(".parquet.tmp")
    pq.write_table(table, tmp, compression="zstd")
    tmp.replace(final)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--shard", default="0/1", help="I/N: hash only keys in shard I of N")
    ap.add_argument("--budget-gb", type=float, default=0, help="stop after about this many GB (0: no limit)")
    ap.add_argument("--max-minutes", type=float, default=0, help="stop cleanly after this long (0: no limit)")
    args = ap.parse_args()
    shard, of = (int(x) for x in args.shard.split("/"))
    todo = pending(shard, of)
    eligible = len(todo)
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
    rows, done, done_bytes, failed, t0 = [], 0, 0, 0, time.time()
    deadline = t0 + args.max_minutes * 60 if args.max_minutes else None
    timed_out = False
    pool = mp.get_context("spawn").Pool(args.workers)
    # chunksize 1: only then is the result an IMapIterator, whose next()
    # takes a timeout (a larger chunksize returns a plain generator).
    results = pool.imap_unordered(digest, todo, chunksize=1)
    while done < len(todo):
        timeout = max(0.1, deadline - time.time()) if deadline else None
        try:
            r = results.next(timeout=timeout)
        except mp.TimeoutError:
            timed_out = True
            break
        rows.append(r)
        done += 1
        done_bytes += r[2]
        failed += r[3] is None
        if len(rows) >= 1000:
            flush(rows)
            rows = []
            rate = done_bytes / (time.time() - t0)
            print(f"{done:,}/{len(todo):,} {done_bytes / 1e12:.2f} TB, {rate / 1e9:.2f} GB/s, "
                  f"{failed} failed", flush=True)
        if deadline and time.time() >= deadline and done < len(todo):
            timed_out = True
            break
    flush(rows)
    # terminate() stops downloads in flight at once; their rows are lost and
    # the next run hashes those tiles again.
    pool.terminate()
    remaining = eligible - done
    print(f"{'stopped at the time limit' if timed_out else 'finished'}: {done - failed:,} hashed, "
          f"{failed} failed, {remaining:,} not reached")
    return 3 if remaining else (1 if failed else 0)


if __name__ == "__main__":
    raise SystemExit(main())
