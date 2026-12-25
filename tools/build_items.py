#!/usr/bin/env python3
"""Build one STAC item per imagery tile, grouped by event, into work/items/.

Inputs, all local:

* work/listing/objects.parquet   the bucket listing (tools/list_bucket.py)
* work/probe/*.parquet           the GeoTIFF headers (tools/probe.py)
* work/checksums/*.parquet       sha256 per (key, ETag) (tools/hash_assets.py)
* work/upstream/noaa_eri_stac.parquet  NOAA's own stac-geoparquet index,
  used for each tile's date and as a cross-check of the footprints

Output: work/items/<event-id>.parquet (stac-geoparquet, links empty) and
work/items/report.json with the counts and the cross-checks.

The footprint is the tile's own extent from its header, reprojected to
WGS 84. The date is NOAA's index date where the index lists the tile, else
the YYYYMMDD at the start of the flight folder name. Both are at 12:00 UTC:
NOAA records the day, not the time. A tile with no georeferencing is left
out and counted in the report.

Run: .venv/bin/python tools/build_items.py
"""
from __future__ import annotations

import asyncio
import json
import math
import re
import shutil
import sys
from collections import defaultdict
from datetime import datetime, timezone

import duckdb
import rustac

from eri_common import (CHECKSUM_DIR, EVENTS_FILE, ITEMS_DIR, LISTING, PROBE_DIR, UPSTREAM_INDEX, probe_source,
                        event_id, flight_id, href, item_id, tile_parts)

STAC_EXTENSIONS = [
    "https://stac-extensions.github.io/projection/v2.0.0/schema.json",
    "https://stac-extensions.github.io/file/v2.1.0/schema.json",
]
COG_TYPE = "image/tiff; application=geotiff; profile=cloud-optimized"
TIFF_TYPE = "image/tiff; application=geotiff"
# A footprint further than this from NOAA's index bbox is reported.
BBOX_TOLERANCE_DEG = 1e-3


def load(con) -> list[tuple]:
    if not any(PROBE_DIR.glob("*.parquet")):
        sys.exit("no probe results; run tools/probe.py")
    con.execute(f"create view listing as select * from '{LISTING}'")
    # The newest complete probe of each (key, etag): no error, and a mask
    # (rows from before the mask field count as not probed).
    con.execute(f"""create view probe as select * from (
        select *, row_number() over (partition by key, etag order by filename desc) rn
        from {probe_source(con, PROBE_DIR)}
        where error is null and mask is not null) where rn = 1""")
    if any(CHECKSUM_DIR.glob("*.parquet")):
        con.execute(f"""create view sums as select key, etag, any_value(sha256) sha256
            from read_parquet('{CHECKSUM_DIR}/*.parquet', union_by_name=true)
            where sha256 is not null group by all""")
    else:
        con.execute("create view sums as select null::varchar key, null::varchar etag, null::varchar sha256 where false")
    con.execute(f"""create view upstream as select
        replace(assets.visual.href, 'https://noaa-eri-pds.s3.amazonaws.com/', '') key,
        datetime, bbox from '{UPSTREAM_INDEX}'""")
    return con.sql("""
        select l.key, l.size, l.etag, l.last_modified, p.width, p.height, p.bands, p.dtype,
               p.compression, p.overviews, p.alpha, p.nodata, p.mask, p.epsg, p.crs_wkt, p.transform,
               p.west, p.south, p.east, p.north, p.cog, s.sha256, u.datetime, u.bbox,
               p.key is null as unprobed
        from listing l
        left join probe p using (key, etag)
        left join sums s using (key, etag)
        left join upstream u using (key)
        order by l.key""").fetchall()


def tile_date(flight: str, upstream_dt) -> tuple[str | None, str]:
    if upstream_dt is not None:
        return upstream_dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "noaa-index"
    m = re.match(r"^(\d{4})(\d{2})(\d{2})", flight)
    if m:
        try:
            d = datetime(int(m[1]), int(m[2]), int(m[3]), 12, tzinfo=timezone.utc)
            return d.strftime("%Y-%m-%dT%H:%M:%SZ"), "flight-name"
        except ValueError:
            pass
    return None, "none"


def gsd_m(transform: list[float], epsg: int | None, lat: float) -> float | None:
    a, e = abs(transform[0]), abs(transform[4])
    # Degrees for the geographic tiles; metres for the UTM ones, including the
    # tiles whose file declares no CRS (a pixel of 0.01 degree would be 1 km).
    if epsg in (4326, 4269) or (epsg is None and a < 0.01):
        gx = a * 111_320 * math.cos(math.radians(lat))
        gy = e * 110_574
        return round((gx + gy) / 2, 3)
    return round((a + e) / 2, 3)


def infer_utm(row: dict) -> tuple[str, float]:
    """The NAD83 UTM zone whose projection of the tile centre lands nearest
    NOAA's footprint centre, and the miss distance in metres."""
    from rasterio.warp import transform as warp

    t = row["transform"]
    cx = t[2] + t[0] * row["width"] / 2
    cy = t[5] + t[4] * row["height"] / 2
    lon = (row["west"] + row["east"]) / 2
    lat = (row["south"] + row["north"]) / 2
    best = None
    base = int((lon + 180) // 6) + 1
    for zone in (base - 1, base, base + 1):
        code = f"EPSG:{26900 + zone}"
        xs, ys = warp(code, "EPSG:4326", [cx], [cy])
        dx = (xs[0] - lon) * 111_320 * math.cos(math.radians(lat))
        dy = (ys[0] - lat) * 110_574
        miss = math.hypot(dx, dy)
        if best is None or miss < best[1]:
            best = (code, miss)
    return best[0], round(best[1], 1)


def make_item(event: str, flight: str, stem: str, row: dict, qualify: bool) -> dict:
    w, s, e, n = row["west"], row["south"], row["east"], row["north"]
    dt, source = tile_date(flight, row["datetime"])
    cog = bool(row["cog"])
    georef = row["georef"]
    if georef == "none":
        title = "Aerial photo, not map-projected (footprint from NOAA's index)"
    else:
        title = "Orthorectified RGB tile"
    title += " (cloud-optimized GeoTIFF)" if cog else " (GeoTIFF, not cloud-optimized)"
    asset = {
        "href": href(row["key"]),
        "type": COG_TYPE if cog else TIFF_TYPE,
        "title": title,
        "description": f"NOAA tile {stem} of flight {flight}, linked in place in s3://noaa-eri-pds/{row['key']}.",
        # A GeoTIFF that is not cloud-optimized keeps NOAA's original bytes:
        # it is a source asset, which Portolan exempts from the COG rule.
        "roles": (["data"] if cog else ["source"]) + (["visual"] if georef != "none" else []),
        "file:size": row["size"],
    }
    if row["sha256"]:
        asset["file:checksum"] = "1220" + row["sha256"]
    props = {
        "datetime": dt,
        "eri:event": event,
        "eri:flight": flight,
        "eri:date_source": source,
        "eri:georeferencing": georef,
        "eri:cog": cog,
        "eri:compression": row["compression"],
        "eri:overviews": row["overviews"],
        "eri:bands": row["bands"],
        # The listed ETag: joins with a bucket listing, and changes when NOAA
        # replaces the file.
        "eri:etag": row["etag"],
        # How GDAL masks the tile, as probe.py recorded it (mask_kind).
        "eri:mask": row["mask"],
        "eri:nodata": row["nodata"],
        "proj:shape": [row["height"], row["width"]],
    }
    if georef != "none":
        props["gsd"] = gsd_m(row["transform"], row["epsg"], (s + n) / 2)
        props["proj:transform"] = [round(v, 12) for v in row["transform"]]
    if row["epsg"]:
        props["proj:code"] = f"EPSG:{row['epsg']}"
    elif row.get("crs_wkt"):
        props["proj:wkt2"] = row["crs_wkt"]
    else:
        # proj:code null: the file declares no CRS (projection extension).
        props["proj:code"] = None
        if row.get("crs_inferred"):
            props["eri:crs_inferred"] = row["crs_inferred"]
    return {
        "type": "Feature",
        "stac_version": "1.1.0",
        "stac_extensions": STAC_EXTENSIONS,
        # The file stem, unless two flights of the event share it: then
        # every copy of that stem is prefixed with its flight.
        "id": item_id(f"{flight_id(flight)}-{stem}" if qualify else stem),
        "collection": event_id(event),
        "geometry": {"type": "Polygon", "coordinates": [[[w, s], [e, s], [e, n], [w, n], [w, s]]]},
        "bbox": [w, s, e, n],
        "properties": props,
        "links": [],
        "assets": {"image": asset},
    }


def main() -> int:
    events = json.loads(EVENTS_FILE.read_text())
    con = duckdb.connect()
    cols = ["key", "size", "etag", "last_modified", "width", "height", "bands", "dtype", "compression",
            "overviews", "alpha", "nodata", "mask", "epsg", "crs_wkt", "transform", "west", "south", "east", "north",
            "cog", "sha256", "datetime", "bbox", "unprobed"]
    rows = [dict(zip(cols, r)) for r in load(con)]
    by_event: dict[str, list[dict]] = defaultdict(list)
    report: dict = {"events": {}, "unprobed": 0, "ungeoreferenced": 0, "excluded_events": {},
                    "bbox_mismatch": 0, "undated": 0}
    seen: dict[str, set] = defaultdict(set)
    incomplete: dict[str, set[str]] = defaultdict(set)  # event -> reasons
    stems: dict[tuple, int] = defaultdict(int)
    for row in rows:
        parts = tile_parts(row["key"])
        if parts:
            stems[(parts[0], item_id(parts[2]))] += 1
    for row in rows:
        parts = tile_parts(row["key"])
        if not parts:
            continue
        event, flight, stem = parts
        if events.get(event, {}).get("exclude"):
            report["excluded_events"][event] = report["excluded_events"].get(event, 0) + 1
            continue
        if row["unprobed"]:
            report["unprobed"] += 1
            incomplete[event].add("unprobed tiles (run tools/probe.py)")
            continue
        if row["west"] is None:
            # The file declares no CRS. NOAA's index still has a footprint:
            # use it. Two cases: a UTM geotransform with the CRS left out
            # (record the UTM zone that puts the tile there), or no
            # geotransform at all (oblique photos, not map-projected).
            ub = row["bbox"]
            if not ub or row["transform"] is None:
                # Left out, like Wilma's tiles: nothing places it on a map.
                report["ungeoreferenced"] += 1
                continue
            row.update(west=ub["xmin"], south=ub["ymin"], east=ub["xmax"], north=ub["ymax"])
            if row["transform"][:5] == [1.0, 0.0, 0.0, 0.0, 1.0]:
                row["georef"] = "none"
                report["not_georeferenced"] = report.get("not_georeferenced", 0) + 1
            else:
                row["georef"] = "transform-only"
                zone, err = infer_utm(row)
                row["crs_inferred"] = zone
                report["crs_missing"] = report.get("crs_missing", 0) + 1
                report["utm_fit_max_m"] = max(report.get("utm_fit_max_m", 0), err)
        else:
            row["georef"] = "full"
        item = make_item(event, flight, stem, row, stems[(event, item_id(stem))] > 1)
        if item["properties"]["datetime"] is None:
            # Left out: a STAC item needs a date (add a rule to dated()).
            report["undated"] += 1
            continue
        if item["id"] in seen[event]:
            sys.exit(f"duplicate item id {item['id']} in {event}")
        seen[event].add(item["id"])
        ub = row["bbox"]
        if ub and max(abs(ub["xmin"] - row["west"]), abs(ub["ymin"] - row["south"]),
                      abs(ub["xmax"] - row["east"]), abs(ub["ymax"] - row["north"])) > BBOX_TOLERANCE_DEG:
            report["bbox_mismatch"] += 1
        by_event[event].append(item)

    # An event with a tile not probed yet is not written at all, so a
    # partial event is never published; tools/sync.py stops on it, and the
    # next run probes on.
    # An event whose every tile was left out (no footprint, no date) would
    # vanish from the catalog: hold it back too, with the reason.
    for event in {parts[0] for r in rows if (parts := tile_parts(r["key"]))} - set(by_event) - set(incomplete):
        if not events.get(event, {}).get("exclude"):
            incomplete[event].add("no usable tile: every tile lacks a footprint or a date in NOAA's index")
    for event in sorted(incomplete):
        by_event.pop(event, None)
    report["incomplete_events"] = {e: sorted(r) for e, r in sorted(incomplete.items())}
    unknown = sorted(set(by_event) - set(events))
    if unknown:
        # A new event gets a collection automatically; tools/events.json only
        # adds a better title and the viewer link. Record it for the sync log.
        report["new_events"] = unknown

    tmp = ITEMS_DIR.with_name("items.tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)

    async def write_all():
        for event, items in sorted(by_event.items()):
            await rustac.write(str(tmp / f"{event_id(event)}.parquet"), items)

    asyncio.run(write_all())
    for event, items in sorted(by_event.items()):
        hashed = sum("file:checksum" in i["assets"]["image"] for i in items)
        report["events"][event] = {
            "items": len(items), "checksummed": hashed,
            "cog": sum(i["properties"]["eri:cog"] for i in items),
            "bytes": sum(i["assets"]["image"]["file:size"] for i in items),
        }
    report["items"] = sum(len(v) for v in by_event.values())
    (tmp / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    shutil.rmtree(ITEMS_DIR, ignore_errors=True)
    tmp.replace(ITEMS_DIR)
    print(f"{report['items']:,} items in {len(by_event)} events -> {ITEMS_DIR}")
    print(json.dumps({k: v for k, v in report.items() if k != "events"}, indent=1))
    for event, reasons in report["incomplete_events"].items():
        print(f"warning: {event} was not written: {'; '.join(reasons)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
