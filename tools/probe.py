#!/usr/bin/env python3
"""Read the GeoTIFF header of every imagery tile that has no cached probe.

For each tile key (see eri_common.TILE_KEY) whose (key, ETag) is not yet in
work/probe/, this opens the file over HTTPS with GDAL, reads only its header
and IFDs, and records the shape, CRS, transform, compression, tiling, internal
overview count, alpha band, the WGS 84 bounds, and whether GDAL's COG
validator accepts it. No pixel data is read.

Results go to work/probe/shard-*.parquet. A rerun probes only new or replaced
tiles, so a sync costs one header read per new tile.

The work splits across machines with --shard I/N (a stable hash of the key
picks the shard), and --max-minutes stops a run cleanly before a CI time limit.

Exit status: 0 all probed, 1 some probes failed, 3 stopped at the time limit
with tiles left (a partial run; rerun to continue).

Run: .venv/bin/python tools/probe.py [--workers 32] [--limit N] [--shard I/N] [--max-minutes M]
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import os
import sys
import time
import zlib

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

from eri_common import LISTING, PROBE_DIR, tile_url, tile_parts

os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
os.environ.setdefault("GDAL_HTTP_MAX_RETRY", "6")
os.environ.setdefault("GDAL_HTTP_RETRY_DELAY", "2")
# Without a timeout one stalled connection can hang a worker forever.
os.environ.setdefault("GDAL_HTTP_TIMEOUT", "60")
os.environ.setdefault("GDAL_HTTP_CONNECTTIMEOUT", "20")
os.environ.setdefault("AWS_NO_SIGN_REQUEST", "YES")
os.environ.pop("AWS_PROFILE", None)

import warnings  # noqa: E402

import rasterio  # noqa: E402  (after the GDAL environment)
from rasterio.enums import MaskFlags  # noqa: E402
from rasterio.warp import transform_bounds  # noqa: E402
from rio_cogeo.cogeo import cog_validate  # noqa: E402

# An ungeoreferenced tile is recorded (epsg and bounds stay null), not warned about.
warnings.filterwarnings("ignore", category=rasterio.errors.NotGeoreferencedWarning)

FIELDS = {
    "key": pa.string(), "etag": pa.string(), "error": pa.string(),
    "width": pa.int32(), "height": pa.int32(), "bands": pa.int16(), "dtype": pa.string(),
    "compression": pa.string(), "tiled": pa.bool_(), "block_x": pa.int32(), "block_y": pa.int32(),
    "overviews": pa.int16(), "alpha": pa.bool_(), "nodata": pa.float64(),
    "epsg": pa.int32(), "crs_wkt": pa.string(), "transform": pa.list_(pa.float64()),
    "west": pa.float64(), "south": pa.float64(), "east": pa.float64(), "north": pa.float64(),
    "cog": pa.bool_(), "cog_errors": pa.string(),
    # How GDAL masks band 1: alpha, nodata, internal (a per-dataset mask
    # band) or none (all pixels valid).
    "mask": pa.string(),
}


def probe(key: str, etag: str) -> dict:
    row = {k: None for k in FIELDS}
    row.update(key=key, etag=etag)
    url = tile_url(key)
    for attempt in range(4):
        try:
            with rasterio.open(url) as ds:
                t = ds.transform
                flags = ds.mask_flag_enums
                epsg = ds.crs.to_epsg() if ds.crs else None
                if ds.crs is None:
                    # Not georeferenced (2005 Wilma frames): no footprint, no item.
                    w = s = e = n = None
                else:
                    w, s, e, n = transform_bounds(ds.crs, "EPSG:4326", *ds.bounds, densify_pts=2)
                row.update(
                    width=ds.width, height=ds.height, bands=ds.count, dtype=ds.dtypes[0],
                    compression=(ds.compression.name if ds.compression else "none"),
                    tiled=bool(ds.profile.get("tiled", False)),
                    block_x=ds.block_shapes[0][1], block_y=ds.block_shapes[0][0],
                    overviews=len(ds.overviews(1)),
                    alpha=any(MaskFlags.alpha in f for f in flags),
                    mask=mask_kind(flags[0]),
                    nodata=ds.nodata, epsg=epsg, crs_wkt=None if epsg else (ds.crs.to_wkt() if ds.crs else None),
                    transform=[t.a, t.b, t.c, t.d, t.e, t.f],
                    west=w, south=s, east=e, north=n,
                )
            ok, errors, _warnings = cog_validate(url, quiet=True)
            # Pin the result to the listed version: if NOAA replaced the
            # tile since the listing, these reads may describe the new file,
            # so record a failure and let a fresh listing probe it again.
            current = current_etag(url)
            if current != etag:
                return dict({k: None for k in FIELDS}, key=key, etag=etag,
                            error=f"etag changed: listed {etag}, now {current}")
            row.update(cog=bool(ok), cog_errors="; ".join(errors)[:500] or None, error=None)
            return row
        except Exception as exc:  # noqa: BLE001 - recorded and retried
            row["error"] = repr(exc)[:500]
            time.sleep(3 * (attempt + 1))
    return row


def mask_kind(flags) -> str:
    if MaskFlags.alpha in flags:
        return "alpha"
    if MaskFlags.nodata in flags:
        return "nodata"
    if MaskFlags.per_dataset in flags:
        return "internal"
    return "none"


_HTTP = None


def current_etag(url: str) -> str | None:
    global _HTTP
    import urllib3

    if _HTTP is None:
        _HTTP = urllib3.PoolManager(maxsize=64, retries=urllib3.Retry(total=6, backoff_factor=1),
                                    timeout=urllib3.Timeout(connect=20, read=60))
    r = _HTTP.request("HEAD", url)
    return (r.headers.get("ETag") or "").strip('"') or None


def in_shard(key: str, shard: int, of: int) -> bool:
    return zlib.crc32(key.encode()) % of == shard


def pending(limit: int | None, shard: int = 0, of: int = 1) -> list[tuple[str, str]]:
    con = duckdb.connect()
    tiles = [(k, e) for k, e in con.sql(f"select key, etag from '{LISTING}' order by key").fetchall()
             if tile_parts(k) and in_shard(k, shard, of)]
    done = set()
    if any(PROBE_DIR.glob("shard-*.parquet")):
        # A row from before the mask field existed counts as not probed.
        done = set(con.sql(f"""select key, etag from read_parquet('{PROBE_DIR}/shard-*.parquet',
            union_by_name = true) where error is null and mask is not null""").fetchall())
    todo = [t for t in tiles if t not in done]
    return todo[:limit] if limit else todo


def flush(rows: list[dict]) -> None:
    if not rows:
        return
    PROBE_DIR.mkdir(parents=True, exist_ok=True)
    table = pa.table({k: pa.array([r[k] for r in rows], t) for k, t in FIELDS.items()})
    # Write beside the glob and rename, so an interrupted write never leaves a
    # truncated file that the next run would fail to read.
    final = PROBE_DIR / f"shard-{time.time_ns()}.parquet"
    tmp = final.with_suffix(".parquet.tmp")
    pq.write_table(table, tmp, compression="zstd")
    tmp.replace(final)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--shard", default="0/1", help="I/N: probe only keys in shard I of N")
    ap.add_argument("--max-minutes", type=float, default=0, help="stop cleanly after this long (0: no limit)")
    args = ap.parse_args()
    shard, of = (int(x) for x in args.shard.split("/"))
    todo = pending(args.limit, shard, of)
    deadline = time.time() + args.max_minutes * 60 if args.max_minutes else None
    print(f"{len(todo):,} tiles to probe", flush=True)
    rows, done, failed, t0 = [], 0, 0, time.time()
    ex = cf.ThreadPoolExecutor(args.workers)
    futures = {ex.submit(probe, *t) for t in todo}
    timed_out = False
    while futures:
        timeout = max(0.0, deadline - time.time()) if deadline else None
        finished, futures = cf.wait(futures, timeout=timeout, return_when=cf.FIRST_COMPLETED)
        for fut in finished:
            row = fut.result()
            rows.append(row)
            done += 1
            failed += row["error"] is not None
        if len(rows) >= 5000:
            flush(rows)
            rows = []
            print(f"{done:,}/{len(todo):,} probed, {failed} failed, {done / (time.time() - t0):.0f}/s", flush=True)
        if deadline and time.time() >= deadline and futures:
            timed_out = True
            break
    flush(rows)
    remaining = len(todo) - done
    print(f"{'stopped at the time limit' if timed_out else 'finished'}: {done - failed:,} probed, "
          f"{failed} failed, {remaining:,} not reached")
    # Leave without waiting for reads still in flight: their rows are lost,
    # and the next run probes them again.
    ex.shutdown(wait=False, cancel_futures=True)
    code = 3 if remaining else (1 if failed else 0)
    sys.stdout.flush()
    os._exit(code)


if __name__ == "__main__":
    raise SystemExit(main())
