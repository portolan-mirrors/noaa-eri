#!/usr/bin/env python3
"""Render catalog/<year>/<event>/thumbnail.png from the event's overview.

The image is the overview mosaic (work/overviews/<event>.tif) drawn over the
Esri World Light Gray canvas, framed 3:2 in Web Mercator as the
portolan-thumbnails skill's frame.py frames a bbox (a 5% margin on each axis,
then the short axis widened to 3:2), but with no cap on the widening. The skill renders vector styles with chiitiler; this collection's data
is a raster, so the same framing is drawn here with rasterio instead.

An event with no overview, because every tile is an oblique photo with no
geotransform, gets its tiles' footprint boxes (NOAA's index) drawn instead.

Most events are long, thin flight lines inside a wide frame, which vanish at
600 x 400 pixels, so the imagery is outlined with a HALO_PX orange halo.
Gate 1 of the skill, automated: the imagery and its halo must cover at least
MIN_COVER of the frame, or the image is not written and the script exits 2. Gate 2,
looking at the image, stays a person's or an agent's job.

Run it before tools/assemble.py, which records the image's file:size and
file:checksum on the collection.

Run: .venv/bin/python tools/thumbnail.py [--events id,id] [--force]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time
import urllib.request
from pathlib import Path

os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")

import numpy as np  # noqa: E402
import rasterio  # noqa: E402
from rasterio.enums import Resampling  # noqa: E402
from rasterio.io import MemoryFile  # noqa: E402
from rasterio.transform import from_bounds  # noqa: E402
from rasterio.warp import reproject  # noqa: E402

import overview  # noqa: E402
from eri_common import CATALOG, ITEMS_DIR, OVERVIEW_DIR, WORK, committed_clean, id_year  # noqa: E402

BASEMAP = ("https://services.arcgisonline.com/ArcGIS/rest/services/Canvas/"
           "World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}")
TILE_CACHE = WORK / "basemap"
WIDTH, HEIGHT = 600, 400
TARGET, MARGIN = 1.5, 0.05
# Below the skill's 3%: with the halo, a flight line covering 0.5% of the
# frame reads clearly (checked by eye on Helene 2024, Irma 2017 and the
# Arthur 2014 footprints); the gate is there to catch a blank image.
MIN_COVER = 0.005
FOOTPRINT_RGB = (217, 95, 2)
HALO_PX = 4


def dilate(mask: np.ndarray, r: int) -> np.ndarray:
    """mask grown by r pixels (a diamond), with numpy alone."""
    out = mask.copy()
    for _ in range(r):
        grown = out.copy()
        grown[1:] |= out[:-1]
        grown[:-1] |= out[1:]
        grown[:, 1:] |= out[:, :-1]
        grown[:, :-1] |= out[:, 1:]
        out = grown
    return out
R = 6378137.0
HALF = math.pi * R


def mx(lon: float) -> float:
    return math.radians(lon) * R


def my(lat: float) -> float:
    lat = max(min(lat, 85.05112878), -85.05112878)
    return R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def frame(bbox: list[float]) -> tuple[float, float, float, float]:
    """The bbox plus a 5% margin per axis, then the short axis widened to
    exactly 3:2, in Web Mercator metres. Unlike the skill's frame.py, the
    widening is not capped: the card is always 3:2, so a long, thin flight
    track gets more basemap around it rather than a stretched image."""
    w, s, e, n = bbox
    x0, x1, y0, y1 = mx(w), mx(e), my(s), my(n)
    dx, dy = (x1 - x0) * MARGIN, (y1 - y0) * MARGIN
    x0, x1, y0, y1 = x0 - dx, x1 + dx, y0 - dy, y1 + dy
    fw, fh = x1 - x0, y1 - y0
    if fw / fh < TARGET:
        pad = (fh * TARGET - fw) / 2
        x0, x1 = x0 - pad, x1 + pad
    else:
        pad = (fw / TARGET - fh) / 2
        y0, y1 = y0 - pad, y1 + pad
    return x0, y0, x1, y1


def fetch_tile(z: int, x: int, y: int) -> np.ndarray:
    path = TILE_CACHE / f"{z}-{x}-{y}.img"
    if not path.exists():
        req = urllib.request.Request(BASEMAP.format(z=z, x=x, y=y),
                                     headers={"User-Agent": "portolan-mirrors-thumbnail/1.0"})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    data = resp.read()
                break
            except OSError:
                if attempt == 3:
                    raise
                time.sleep(2 * (attempt + 1))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    with MemoryFile(path.read_bytes()) as mem, mem.open() as ds:
        return ds.read(indexes=[1, 2, 3]) if ds.count >= 3 else np.repeat(ds.read(1)[None], 3, axis=0)


def basemap(bounds: tuple[float, float, float, float]) -> np.ndarray:
    x0, y0, x1, y1 = bounds
    # The zoom whose tiles are at least as fine as the output pixels.
    z = max(0, min(17, math.ceil(math.log2(2 * HALF * WIDTH / (256 * (x1 - x0))))))
    size = 2 * HALF / 2 ** z
    tx0, tx1 = int((x0 + HALF) // size), int((x1 + HALF) // size)
    ty0, ty1 = int((HALF - y1) // size), int((HALF - y0) // size)
    n = 2 ** z
    mosaic = np.zeros((3, (ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256), dtype="uint8")
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            if 0 <= ty < n:
                tile = fetch_tile(z, tx % n, ty)
                mosaic[:, (ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = tile
    src_transform = from_bounds(tx0 * size - HALF, HALF - (ty1 + 1) * size, (tx1 + 1) * size - HALF,
                                HALF - ty0 * size, mosaic.shape[2], mosaic.shape[1])
    out = np.zeros((3, HEIGHT, WIDTH), dtype="uint8")
    reproject(mosaic, out, src_transform=src_transform, src_crs="EPSG:3857",
              dst_transform=from_bounds(*bounds, WIDTH, HEIGHT), dst_crs="EPSG:3857",
              resampling=Resampling.bilinear)
    return out


def footprints(event: str) -> tuple[list, str]:
    """The footprint boxes of an event's tiles and a signature of them."""
    import hashlib

    import duckdb

    rows = duckdb.sql(f"""select bbox.xmin, bbox.ymin, bbox.xmax, bbox.ymax, assets.image.href
        from '{ITEMS_DIR / f"{event}.parquet"}' order by 5""").fetchall()
    # "v3": all four corners, unrounded (repr of a float is lossless).
    sig = hashlib.sha256(("v3\0" + "\0".join(f"{r[4]} {r[0]!r} {r[1]!r} {r[2]!r} {r[3]!r}"
                                               for r in rows)).encode()).hexdigest()
    return [r[:4] for r in rows], sig


def write_png(target: Path, out: np.ndarray) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".png.part")
    with rasterio.open(tmp, "w", driver="PNG", width=WIDTH, height=HEIGHT, count=3, dtype="uint8") as dst:
        dst.write(out)
    tmp.replace(target)
    aux = tmp.with_name(tmp.name + ".aux.xml")
    if aux.exists():
        aux.unlink()


def gate_text(cover: float) -> str:
    """cover against MIN_COVER in pixels, which never round to a tie."""
    total = WIDTH * HEIGHT
    return (f"{round(cover * total):,} of {total:,} pixels ({cover:.2%}); "
            f"gate 1 needs {math.ceil(MIN_COVER * total):,}")


def composite(rgba: np.ndarray, base_fn) -> tuple[np.ndarray | None, float]:
    """The imagery over the basemap (base_fn(), fetched only when needed),
    on an orange halo HALO_PX wide; and the share of the frame that imagery
    and halo cover. None for the image when that share is under MIN_COVER."""
    halo = dilate(rgba[3] > 0, HALO_PX)
    cover = float(halo.mean())
    if cover < MIN_COVER:
        return None, cover
    alpha = rgba[3:4].astype("float32") / 255
    base = base_fn().astype("float32")
    base[:, halo] = np.array(FOOTPRINT_RGB, dtype="float32")[:, None]
    return (rgba[:3].astype("float32") * alpha + base * (1 - alpha)).round().astype("uint8"), cover


def digest(path: Path) -> str | None:
    """sha256 multihash of path, as file:checksum records it; None if absent."""
    if not path.exists():
        return None
    return "1220" + hashlib.sha256(path.read_bytes()).hexdigest()


def stamp_holds(stamp: Path, target: Path, field: str, value: str) -> bool:
    """True when stamp says target was drawn from value and target is still
    the image it drew (its checksum is in the stamp)."""
    try:
        s = json.loads(stamp.read_text())
    except (OSError, ValueError):
        return False  # missing, or cut short: a cache miss
    if not isinstance(s, dict):
        return False
    return s.get(field) == value and s.get("png") is not None and s.get("png") == digest(target)


def write_stamp(stamp: Path, target: Path, **values) -> None:
    tmp = stamp.with_name(stamp.name + ".part")
    tmp.write_text(json.dumps({**values, "png": digest(target)}) + "\n")
    tmp.replace(stamp)


def render_footprints(event: str, target: Path, stamp: Path, force: bool) -> str:
    """For an event with no overview (only oblique photos with no geotransform):
    the tiles' footprint boxes, from NOAA's index, over the basemap."""
    from rasterio.features import rasterize
    from shapely.geometry import box

    boxes, sig = footprints(event)
    # Unchanged when the stamp, or else the tracked collection's thumbnail
    # asset, records these footprints and the image's current checksum.
    published = CATALOG / id_year(event) / event / "collection.json"
    asset = (json.loads(published.read_text()).get("assets", {}).get("thumbnail", {})
             if published.exists() else {})
    # The same rule as assemble.thumbnail_asset(): without a valid stamp,
    # only the committed, unmodified image counts.
    held = not force and stamp_holds(stamp, target, "footprints_signature", sig) or (
        asset.get("eri:footprints_signature") == sig and asset.get("file:checksum") == digest(target)
        and committed_clean(target, published))
    if not force and target.exists() and held:
        return "unchanged"
    bbox = [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]
    bounds = frame(bbox)
    transform = from_bounds(*bounds, WIDTH, HEIGHT)
    shapes = [box(mx(w), my(s), mx(e), my(n)) for w, s, e, n in boxes]
    fill = rasterize(shapes, out_shape=(HEIGHT, WIDTH), transform=transform, fill=0, default_value=1,
                     dtype="uint8").astype(bool)
    edge = rasterize([g.boundary for g in shapes], out_shape=(HEIGHT, WIDTH), transform=transform, fill=0,
                     default_value=1, dtype="uint8", all_touched=True).astype(bool)
    cover = float(fill.mean())
    if cover < MIN_COVER:
        return f"FAILED gate 1: footprints cover {gate_text(cover)}"
    out = basemap(bounds).astype("float32")
    color = np.array(FOOTPRINT_RGB, dtype="float32")[:, None]
    out[:, fill] = out[:, fill] * 0.45 + color * 0.55
    out[:, edge] = color
    write_png(target, out.round().astype("uint8"))
    write_stamp(stamp, target, footprints_signature=sig, cover=round(cover, 4))
    return f"written from footprints, which cover {cover:.0%} of the frame"


def render(event: str, force: bool) -> str:
    tif = OVERVIEW_DIR / f"{event}.tif"
    meta_path = OVERVIEW_DIR / f"{event}.json"
    target = CATALOG / id_year(event) / event / "thumbnail.png"
    stamp = OVERVIEW_DIR / f"{event}.thumbnail.json"
    if not tif.exists() or not meta_path.exists():
        if (ITEMS_DIR / f"{event}.parquet").exists() and overview.load_tiles(event) == []:
            OVERVIEW_DIR.mkdir(parents=True, exist_ok=True)
            return render_footprints(event, target, stamp, force)
        return "no overview"
    meta = json.loads(meta_path.read_text())
    if not (ITEMS_DIR / f"{event}.parquet").exists() or \
            meta.get("tiles_signature") != overview.tiles_signature(overview.load_tiles(event)):
        # No current items (the event falls back to its published index), or
        # an overview from another tile set: leave the thumbnail alone.
        return "overview does not match the current items; skipped"
    if not force and target.exists() and stamp_holds(stamp, target, "tiles_signature", meta["tiles_signature"]):
        return "unchanged"
    bounds = frame(meta["bbox"])
    dst_transform = from_bounds(*bounds, WIDTH, HEIGHT)
    rgba = np.zeros((4, HEIGHT, WIDTH), dtype="uint8")
    with rasterio.open(tif) as ds:
        reproject(rasterio.band(ds, [1, 2, 3, 4]), rgba, dst_transform=dst_transform, dst_crs="EPSG:3857",
                  resampling=Resampling.bilinear)
    out, cover = composite(rgba, lambda: basemap(bounds))
    if out is None:
        return f"FAILED gate 1: imagery and its halo cover {gate_text(cover)}"
    write_png(target, out)
    write_stamp(stamp, target, tiles_signature=meta["tiles_signature"], cover=round(cover, 4))
    return f"written, imagery and its halo cover {cover:.0%} of the frame"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--events", help="comma-separated event ids (default: every overview)")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    events = args.events.split(",") if args.events else sorted(
        {p.stem for p in OVERVIEW_DIR.glob("*.tif")} | {p.stem for p in ITEMS_DIR.glob("*.parquet")})
    failed = 0
    for ev in events:
        result = render(ev, args.force)
        failed += result.startswith("FAILED")
        print(f"{ev}: {result}", flush=True)
    # 2, not 1: a failed coverage gate is an expected outcome the sync
    # tolerates; any other error exits 1 through the traceback.
    return 2 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
