#!/usr/bin/env python3
"""Build one small overview COG per event from the tiles' own overviews.

Each NOAA tile is a GeoTIFF with internal overview levels (five of them on
the tiles probed at the first build). For an event, this script picks a WGS 84
grid of at most MAX_PX pixels on the long side over the event's extent,
reads each tile at about that resolution (GDAL serves the read from the
nearest internal overview, so only a few kilobytes of each tile move),
reprojects it onto the grid and pastes it, oldest flight first so the latest
imagery is on top, then stretches each colour band to its own 2nd-98th
percentile over the opaque pixels. Pixels a tile marks as transparent, and pure black collar
pixels of tiles with no mask, stay transparent.

Output: work/overviews/<event-id>.tif, an RGBA COG (DEFLATE), and
work/overviews/<event-id>.json with its grid and the tiles signature it was
built from, so an unchanged event is not rebuilt.

Run: .venv/bin/python tools/overview.py [--events id,id] [--workers 16] [--force] [--skip-published]
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import math
import os
import sys
import multiprocessing as mp
import time
import urllib.error
import urllib.request

os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
os.environ.setdefault("GDAL_HTTP_MAX_RETRY", "6")
os.environ.setdefault("GDAL_HTTP_RETRY_DELAY", "2")
os.environ.setdefault("GDAL_HTTP_TIMEOUT", "60")
os.environ.setdefault("GDAL_HTTP_CONNECTTIMEOUT", "20")
os.environ.setdefault("AWS_NO_SIGN_REQUEST", "YES")
os.environ.pop("AWS_PROFILE", None)

import duckdb  # noqa: E402
import numpy as np  # noqa: E402
import rasterio  # noqa: E402
from rasterio.enums import MaskFlags, Resampling  # noqa: E402
from rasterio.transform import from_origin  # noqa: E402
from rasterio.warp import reproject  # noqa: E402

from eri_common import CATALOG, id_year, ITEMS_DIR, OVERVIEW_DIR  # noqa: E402
from eri_site import public_url  # noqa: E402

MAX_PX = 2048
# Part of every tiles signature: bump it when a change to render_tile,
# paste, stretch or STRETCH changes the pixels, so every overview is rebuilt
# once. tools/assemble.py's overview description states STRETCH's
# percentiles: change it with them.
RENDERER = "4"
# Per-band stretch of the finished mosaic: each colour band's STRETCH
# percentiles over the opaque pixels map to 1 and 255. NOAA's tiles are dark,
# low-contrast aerial frames (most values sit in a narrow band), which read
# as a muddy grey-brown on a map at overview scale.
STRETCH = (2.0, 98.0)


def tiles_signature(tiles: list[tuple]) -> str:
    """A digest of everything an overview is drawn from: each tile's href,
    ETag (a replaced file), date (the paste order), CRS, transform, shape,
    footprint and mask kind, plus RENDERER (bump it when the drawing
    changes). Checksums are left out, so their backfill rebuilds nothing."""
    h = hashlib.sha256(RENDERER.encode())
    for t in sorted(tiles, key=lambda t: t[0]):
        h.update(repr((t[0], t[10], str(t[8]), t[1], list(t[2]), list(t[3]), t[4:8], t[11])).encode())
    return h.hexdigest()


def published_signature(event: str) -> str | None:
    """The tiles signature recorded on the tracked collection's overview, if
    the published overview.tif is the file that asset describes (an earlier
    sync may have uploaded a newer one and failed to commit); else None."""
    path = CATALOG / id_year(event) / event / "collection.json"
    if not path.exists():
        return None
    asset = json.loads(path.read_text()).get("assets", {}).get("overview") or {}
    if not asset.get("eri:tiles_signature"):
        return None
    h = hashlib.sha256()
    try:
        with urllib.request.urlopen(public_url(f"{id_year(event)}/{event}/overview.tif"), timeout=120) as r:
            for chunk in iter(lambda: r.read(1 << 20), b""):
                h.update(chunk)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise
    return asset["eri:tiles_signature"] if "1220" + h.hexdigest() == asset.get("file:checksum") else None


def load_tiles(event: str) -> list[tuple]:
    path = ITEMS_DIR / f"{event}.parquet"
    cols = {r[0] for r in duckdb.sql(f"describe select * from '{path}'").fetchall()}
    code = '"proj:code"' if "proj:code" in cols else "null"
    inferred = '"eri:crs_inferred"' if "eri:crs_inferred" in cols else "null"
    wkt = '"proj:wkt2"' if "proj:wkt2" in cols else "null"
    mask = '"eri:mask"' if "eri:mask" in cols else "null"
    if "proj:transform" not in cols:
        return []  # every tile is an oblique photo with no geotransform
    return duckdb.sql(f"""
        select assets.image.href, coalesce({code}, {wkt}, {inferred}) crs,
               "proj:transform", "proj:shape", bbox.xmin, bbox.ymin, bbox.xmax, bbox.ymax,
               datetime, "eri:bands", "eri:etag", {mask}
        from '{path}' where "eri:georeferencing" <> 'none' order by datetime, id""").fetchall()


def downsampled_transform(tr, shape, out_w: int, out_h: int) -> rasterio.Affine:
    """The transform of a tile of shape (rows, cols) read at out_h x out_w.
    Column terms (a, d) scale with the width, row terms (b, e) with the
    height; b and d are 0 in every NOAA tile, but stay correct if not."""
    a, b, c, d, e, f = tr
    sx, sy = shape[1] / out_w, shape[0] / out_h
    return rasterio.Affine(a * sx, b * sy, c, d * sx, e * sy, f)


def tile_alpha(rgb: np.ndarray, mask: np.ndarray, all_valid: bool, kind: str | None) -> np.ndarray:
    """The alpha of a tile read at reduced resolution (0 or 255).

    The mask GDAL reports, except where it cannot be trusted: with no alpha,
    nodata or mask band (all_valid) the black collar is data to GDAL, and
    an internal mask band ("internal") marks every pixel valid at its
    overview levels in every 2020 tile sampled. There pure black is fill."""
    if all_valid or kind == "internal":
        return np.where((rgb.max(axis=0) > 0) & (mask > 0), 255, 0).astype("uint8")
    return np.where(mask > 0, 255, 0).astype("uint8")


def render_tile(grid, tile) -> tuple[int, int, np.ndarray] | str | None:
    """Read one tile at about the grid's resolution and reproject it onto its
    window of the grid. Runs in a worker process: GDAL reads from threads of
    one process serialize, and scale only across processes. Returns (row0,
    col0, rgba), an error string, or None for a tile outside the grid."""
    url, crs, tr, shape, w, s, e, n, _dt, _bands, _etag, _mask = tile
    res, x0, y0, width, height = grid
    if not crs:
        return f"{url}: no CRS to reproject from (proj:code, proj:wkt2 and eri:crs_inferred are all null)"
    col0 = max(0, int(math.floor((w - x0) / res)) - 1)
    col1 = min(width, int(math.ceil((e - x0) / res)) + 1)
    row0 = max(0, int(math.floor((y0 - n) / res)) - 1)
    row1 = min(height, int(math.ceil((y0 - s) / res)) + 1)
    if col1 <= col0 or row1 <= row0:
        return None
    dst_w, dst_h = col1 - col0, row1 - row0
    # Read at about twice the grid resolution; GDAL picks the overview.
    out_w = max(2, min(shape[1], 2 * dst_w))
    out_h = max(2, min(shape[0], 2 * dst_h))
    for attempt in range(4):
        try:
            with rasterio.open(url) as ds:
                rgb = ds.read([1, 2, 3], out_shape=(3, out_h, out_w), resampling=Resampling.average)
                mask = ds.read_masks(1, out_shape=(out_h, out_w), resampling=Resampling.nearest)
                all_valid = MaskFlags.all_valid in ds.mask_flag_enums[0]
            break
        except Exception as exc:  # noqa: BLE001 - retried
            err = repr(exc)
            time.sleep(3 * (attempt + 1))
    else:
        return f"{url}: {err}"
    alpha = tile_alpha(rgb, mask, all_valid, _mask)
    src = np.concatenate([rgb, alpha[None]], axis=0)
    src_transform = downsampled_transform(tr, shape, out_w, out_h)
    dst = np.zeros((4, dst_h, dst_w), dtype="uint8")
    dst_transform = from_origin(x0 + col0 * res, y0 - row0 * res, res, res)
    reproject(src, dst, src_transform=src_transform, src_crs=crs, dst_transform=dst_transform,
              dst_crs="EPSG:4326", resampling=Resampling.nearest)
    return row0, col0, dst


def paste(canvas, result) -> None:
    row0, col0, dst = result
    valid = dst[3] > 0
    window = canvas[:, row0:row0 + dst.shape[1], col0:col0 + dst.shape[2]]
    window[:, valid] = dst[:, valid]


def stretch(canvas: np.ndarray) -> None:
    """Stretch each colour band in place over the opaque pixels (see STRETCH).
    The bands are stretched separately, which also takes out the colour cast
    some flights have; alpha is unchanged."""
    valid = canvas[3] > 0
    if not valid.any():
        return
    for b in range(3):
        v = canvas[b][valid]
        lo, hi = np.percentile(v, STRETCH)
        if hi <= lo:
            continue
        out = (v.astype(np.float32) - lo) / (hi - lo) * 254 + 1
        canvas[b][valid] = np.clip(np.round(out), 1, 255).astype(np.uint8)


def build(event: str, pool, force: bool, skip_published: bool = False) -> dict | None:
    tiles = load_tiles(event)
    if not tiles:
        # Only oblique photos: nothing to mosaic. Drop an overview left from
        # an earlier tile set, so nothing downstream draws or lists it.
        for stale in (OVERVIEW_DIR / f"{event}.tif", OVERVIEW_DIR / f"{event}.json"):
            stale.unlink(missing_ok=True)
        return None
    sig = tiles_signature(tiles)
    if skip_published and not force and published_signature(event) == sig:
        return {"unchanged": True}
    meta_path = OVERVIEW_DIR / f"{event}.json"
    out = OVERVIEW_DIR / f"{event}.tif"
    if not force and out.exists() and meta_path.exists():
        meta = json.loads(meta_path.read_text())
        if meta.get("tiles_signature") == sig:
            return meta
    w = min(t[4] for t in tiles)
    s = min(t[5] for t in tiles)
    e = max(t[6] for t in tiles)
    n = max(t[7] for t in tiles)
    res = max(e - w, n - s) / MAX_PX
    width = max(1, int(math.ceil((e - w) / res)))
    height = max(1, int(math.ceil((n - s) / res)))
    canvas = np.zeros((4, height, width), dtype="uint8")
    grid = (res, w, n, width, height)
    t0 = time.time()
    # Paste in date order (map keeps the input order), so a later flight
    # always lands on top of an earlier one.
    errors: list[str] = []
    by_date: dict = {}
    for t in tiles:
        by_date.setdefault(t[8], []).append(t)
    for day in sorted(by_date):
        batch = by_date[day]
        results = list(pool.map(render_tile, [grid] * len(batch), batch, chunksize=4))
        # Up to two more passes over the failed reads, then paste the whole
        # day in its original order, so a retry never changes the stacking.
        for _attempt in range(2):
            redo = [i for i, r in enumerate(results) if isinstance(r, str)]
            if not redo:
                break
            for i, r in zip(redo, pool.map(render_tile, [grid] * len(redo), [batch[i] for i in redo])):
                results[i] = r
        for r in results:
            if isinstance(r, str):
                errors.append(r)
            elif r is not None:
                paste(canvas, r)
    if errors:
        # An incomplete mosaic is never saved under the full tiles signature:
        # the previous overview stays, and the next run tries again.
        sys.exit(f"{event}: {len(errors)} tile reads failed after retries, first: {errors[0]}")
    stretch(canvas)
    OVERVIEW_DIR.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp.tif")
    profile = dict(driver="COG", width=width, height=height, count=4, dtype="uint8", crs="EPSG:4326",
                   transform=from_origin(w, n, res, res), compress="DEFLATE", predictor=2,
                   blocksize=512, overview_resampling="average")
    with rasterio.open(tmp, "w", **profile) as dst:
        dst.write(canvas)
        dst.colorinterp = [rasterio.enums.ColorInterp.red, rasterio.enums.ColorInterp.green,
                           rasterio.enums.ColorInterp.blue, rasterio.enums.ColorInterp.alpha]
    tmp.replace(out)
    dates = sorted(str(d) for d in by_date)
    meta = {"event": event, "tiles": len(tiles), "failed_reads": len(errors), "tiles_signature": sig,
            "width": width, "height": height, "resolution_deg": res, "bbox": [w, s, e, n],
            "start": dates[0], "end": dates[-1], "seconds": round(time.time() - t0)}
    meta_path.write_text(json.dumps(meta, indent=1) + "\n")
    return meta


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--events", help="comma-separated event ids (default: every work/items file)")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--skip-published", action="store_true",
                    help="skip an event whose tracked collection.json records the same tiles signature "
                         "(the sync: its runner has no work/overviews from earlier runs)")
    args = ap.parse_args()
    events = args.events.split(",") if args.events else sorted(p.stem for p in ITEMS_DIR.glob("*.parquet"))
    pool = cf.ProcessPoolExecutor(args.workers, mp_context=mp.get_context("spawn"))
    for ev in events:
        meta = build(ev, pool, args.force, args.skip_published)
        if meta is None:
            print(f"{ev}: no map-projected tiles, no overview", flush=True)
            continue
        if meta.get("unchanged"):
            print(f"{ev}: tiles unchanged since the published overview", flush=True)
            continue
        print(f"{ev}: {meta['tiles']} tiles -> {meta['width']}x{meta['height']} "
              f"({meta['failed_reads']} failed reads, {meta.get('seconds', 0)}s)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
