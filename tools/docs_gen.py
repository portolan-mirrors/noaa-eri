"""Generated README.md and AGENTS.md text for years, events, flights and cells.

Every number written here is computed from the items at build time, and the
documents are regenerated whenever an event changes, so the prose cannot
drift from the index. Each collection document also carries "claim check"
queries (tests/test_doc_queries.py runs them against the published index).
"""
from __future__ import annotations

import re
import statistics
from collections import Counter
from pathlib import Path

import pyarrow.parquet as pq

from eri_common import CATALOG, HTTPS_BASE, flight_id
from eri_site import (BIG_DATA_GUIDE, DATA_DOCS, REGISTRY_PAGE, VIEWER_INDEX, browser_url, nav_markdown,
                      public_url)

LICENSE_TEXT = (
    "U.S. federal government work, in the public domain in the United States. NOAA's terms on the "
    f"[Registry of Open Data on AWS]({REGISTRY_PAGE}) say the data \"are open to the public and can be "
    "used as desired\". NOAA requests attribution for unaltered data and asks that no one state or imply "
    "NOAA endorsement, or present modified data as original NOAA data. The STAC `license` field is "
    "`other`, with links to those terms."
)

COLUMN_DOCS = {
    "type": "Always Feature.",
    "stac_version": "STAC version of the item, 1.1.0.",
    "stac_extensions": "Schema URIs of the STAC extensions the item uses (projection, file).",
    "id": "Item id: the tile's file stem, lowercased; prefixed with the flight id where two flights of the event share a stem. Unique within the collection.",
    "geometry": "Tile footprint, WGS 84 longitude and latitude. From the tile's own header where it declares a CRS, else from NOAA's index.",
    "bbox": "Footprint bounding box (xmin, ymin, xmax, ymax).",
    "collection": "Collection id (the event).",
    "links": "Empty in the index; the item JSON carries the structural links.",
    "assets": "The tile: assets.image with href (HTTPS URL in NOAA's bucket), type, title, description, roles, file:size and, once hashed, file:checksum (sha256 multihash).",
    "datetime": "Acquisition day at 12:00 UTC. NOAA records the day, not the time; see eri:date_source.",
    "eri:event": "NOAA's event folder in the bucket, e.g. 2024_Hurricane_Helene.",
    "eri:flight": "NOAA's flight folder under the event, e.g. 20240927a_RGB. Join key to the flight subcatalogs.",
    "eri:date_source": "Where datetime comes from: noaa-index (NOAA's stac-geoparquet index) or flight-name (the YYYYMMDD that starts the flight folder).",
    "eri:georeferencing": "full (the file declares a CRS and geotransform), transform-only (a UTM geotransform but no CRS in the file) or none (an oblique photo with no geotransform; footprint from NOAA's index).",
    "eri:cog": "True when GDAL's COG validator (rio-cogeo) accepts the file.",
    "eri:compression": "TIFF compression read from the header: jpeg, lzw, deflate, none and so on.",
    "eri:overviews": "Number of internal overview levels in the file.",
    "eri:bands": "Band count: 3 (RGB) or 4 (RGB plus an alpha band, by the file's color interpretation).",
    "eri:etag": "The object's ETag in NOAA's bucket listing when this item was built. It changes when NOAA replaces the file. Most are multipart ETags, not MD5 checksums.",
    "eri:mask": "How GDAL masks the tile: alpha (by the alpha band), nodata (by eri:nodata, which then takes precedence over the alpha band), internal (by a mask band stored in the file) or none (every pixel valid).",
    "eri:nodata": "The nodata value the file declares, or null.",
    "eri:crs_inferred": "For transform-only tiles: the NAD83 UTM zone (EPSG code) that puts the tile's centre on NOAA's footprint. Inferred by this mirror, not declared by NOAA.",
    "gsd": "Approximate ground sample distance in metres, from the pixel size at the tile centre.",
    "proj:code": "CRS the file declares, as EPSG:<code>; null when the file declares none.",
    "proj:wkt2": "CRS as WKT2, for a CRS with no EPSG code.",
    "proj:shape": "Raster size as [rows, columns].",
    "proj:transform": "Affine geotransform [a, b, c, d, e, f] in the file's CRS units.",
}


PLACEHOLDER_DATETIME = ("January 1 of the folder's year at 12:00 UTC for every tile: NOAA's placeholder for "
                        "this baseline, not an acquisition date. It does not order the tiles.")


def placeholder_dated(items: list[dict]) -> bool:
    """Every tile dated January 1: NOAA's placeholder (the pre-event baselines)."""
    return all(i["properties"]["datetime"][5:10] == "01-01" for i in items)


def items_columns(parquet: Path, placeholder: bool = False) -> list[dict]:
    schema = pq.read_schema(parquet)
    out = []
    for field in schema:
        desc = PLACEHOLDER_DATETIME if placeholder and field.name == "datetime" else COLUMN_DOCS.get(field.name)
        if desc is None:
            raise KeyError(f"items.parquet column {field.name!r} has no description in docs_gen.COLUMN_DOCS")
        out.append({"name": field.name, "type": str(field.type).split("<")[0], "description": desc})
    return out


# ------------------------------------------------------------------ stats

def day(dt: str) -> str:
    return dt[:10]


def flight_stats(items: list[dict]) -> dict:
    props = [i["properties"] for i in items]
    gsds = [p["gsd"] for p in props if p.get("gsd")]
    return {
        "tiles": len(items),
        "bytes": sum(i["assets"]["image"]["file:size"] for i in items),
        "start": day(min(p["datetime"] for p in props)),
        "end": day(max(p["datetime"] for p in props)),
        "cog": sum(bool(p.get("eri:cog")) for p in props),
        "compression": sorted(Counter(p.get("eri:compression") for p in props).items(), key=lambda kv: -kv[1]),
        "georef": dict(Counter(p.get("eri:georeferencing") for p in props)),
        "crs": dict(Counter(p.get("proj:code") or p.get("eri:crs_inferred") or "none" for p in props)),
        "gsd": round(statistics.median(gsds), 2) if gsds else None,
        "hashed": sum("file:checksum" in i["assets"]["image"] for i in items),
    }


def human_bytes(n: int) -> str:
    if n >= 1e12:
        return f"{n / 1e12:.2f} TB"
    if n >= 1e9:
        return f"{n / 1e9:.1f} GB"
    return f"{n / 1e6:.0f} MB"


def gsd_text(gsd: float | None) -> str:
    if gsd is None:
        return "n/a"
    return f"{gsd * 100:.0f} cm" if gsd < 1 else f"{gsd:.1f} m"


def compression_text(pairs) -> str:
    return ", ".join(f"{c or 'none'} ({n:,})" for c, n in pairs)


# -------------------------------------------------------------- cells, flights

def cell_docs(coll_title: str, flight: str, cid: str, k: int, items: list[dict], rel: str) -> tuple[str, str]:
    ids = sorted(i["id"] for i in items)
    readme = (
        f"# {flight}, cell {cid}\n\n{nav_markdown(rel + '/catalog.json')}\n\n"
        f"{len(items)} tiles of NOAA flight {flight} ({coll_title}) whose centres fall in the 1/{k} degree "
        f"grid cell with lower-left corner {cid}. The cell exists to keep catalogs small; it has no meaning "
        "in NOAA's data.\n\n"
        "License: U.S. public domain (see the collection README). Source: NOAA National Geodetic Survey, "
        "bucket s3://noaa-eri-pds, linked in place.\n"
    )
    agents = (
        f"# Agent guide: {flight}, cell {cid}\n\n"
        "This is a grouping catalog. Read the collection's [AGENTS.md](../../AGENTS.md), and query the "
        "collection's `items.parquet` instead of crawling cells.\n\n"
        f"Items here: {', '.join(ids[:5])}{' and more' if len(ids) > 5 else ''}.\n"
    )
    return readme, agents


def flight_docs(coll_title: str, flight: str, st: dict, ncells: int, k: int, rel: str) -> tuple[str, str]:
    dates = st["start"] if st["start"] == st["end"] else f"{st['start']} to {st['end']}"
    readme = (
        f"# {coll_title}: flight {flight}\n\n{nav_markdown(rel + '/catalog.json')}\n\n"
        f"NOAA flight folder `{flight}`: {st['tiles']:,} tiles, {human_bytes(st['bytes'])}, dated {dates}, "
        f"grouped in {ncells} cells of 1/{k} degree. Compression: {compression_text(st['compression'])}. "
        f"{st['cog']:,} of {st['tiles']:,} tiles are cloud-optimized GeoTIFFs. Median ground sample distance "
        f"{gsd_text(st['gsd'])}.\n\n"
        f"Source: <{HTTPS_BASE}index.html> (folder `{flight}` of the event). "
        "License: U.S. public domain (see the collection README).\n"
    )
    agents = (
        f"# Agent guide: flight {flight}\n\n"
        "A grouping catalog for one NOAA flight folder. Read the collection's [AGENTS.md](../AGENTS.md). "
        f"Select this flight's tiles from the collection's `items.parquet` with "
        f"`\"eri:flight\" = '{flight}'`.\n"
    )
    return readme, agents


# ---------------------------------------------------------------- collections

def collection_description(prefix: str, title: str, meta: dict, items: list[dict], fs: dict) -> str:
    starts = min(s["start"] for s in fs.values())
    ends = max(s["end"] for s in fs.values())
    total = sum(s["bytes"] for s in fs.values())
    if meta.get("kind") in ("pre-event", "other"):
        what = f"Aerial imagery NOAA filed under {prefix}"
    else:
        what = f"Aerial imagery NOAA flew after {'the ' if title[:1].isdigit() else ''}{title}"
    flights = f"{len(fs)} flight{'s' if len(fs) != 1 else ''}"
    return (f"{what}: {len(items):,} tiles from {flights} dated {starts} to {ends} "
            f"({human_bytes(total)}). Each item links one GeoTIFF in place in NOAA's public bucket "
            f"s3://noaa-eri-pds/{prefix}/. Read the agent guide before querying.")


def collection_docs(prefix: str, title: str, meta: dict, doc: dict, items: list[dict], fs: dict,
                    rel_dir: str) -> tuple[str, str]:
    url = public_url(f"{rel_dir}/items.parquet")
    n = len(items)
    total = sum(s["bytes"] for s in fs.values())
    cog = sum(s["cog"] for s in fs.values())
    hashed = sum(s["hashed"] for s in fs.values())
    georef = Counter()
    crs = Counter()
    comp = Counter()
    for s in fs.values():
        georef.update(s["georef"])
        crs.update(s["crs"])
        comp.update(dict(s["compression"]))
    starts = min(s["start"] for s in fs.values())
    ends = max(s["end"] for s in fs.values())
    days = len({i["properties"]["datetime"][:10] for i in items})
    via = meta.get("viewer")
    bbox = doc["extent"]["spatial"]["bbox"][0]
    # a point inside the first tile, for the point query
    first = min(items, key=lambda i: (i["properties"]["datetime"], i["id"]))
    px = round((first["bbox"][0] + first["bbox"][2]) / 2, 4)
    py = round((first["bbox"][1] + first["bbox"][3]) / 2, 4)

    rows = ["| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |",
            "|---|---|---:|---:|---|---:|---:|---|"]
    for f, s in sorted(fs.items()):
        dates = s["start"] if s["start"] == s["end"] else f"{s['start']} to {s['end']}"
        rows.append(f"| [{f}]({browser_url(f'{rel_dir}/{flight_id(f)}/catalog.json')}) | {dates} | {s['tiles']:,} | "
                    f"{human_bytes(s['bytes'])} | {', '.join(c or 'none' for c, _ in s['compression'])} | "
                    f"{s['cog']:,} | {gsd_text(s['gsd'])} | {', '.join(sorted(s['crs']))} |")

    limits = []
    if cog < n:
        limits.append(f"{n - cog:,} of {n:,} tiles are not cloud-optimized GeoTIFFs (`eri:cog` false). They are "
                      "listed as `source` assets with the plain GeoTIFF media type. Reading a window from one "
                      "may fetch much more of the file than a COG would. This mirror does not convert them.")
    if comp.get("jpeg"):
        limits.append(f"{comp['jpeg']:,} tiles use lossy JPEG compression inside the GeoTIFF.")
    masks = Counter(i["properties"].get("eri:mask") for i in items)
    if masks.get("none"):
        limits.append(f"{masks['none']:,} tiles have no mask: no alpha band, no nodata value and no mask "
                      "band. Black pixels around the imaged area read as data."
                      + (" This mirror's overview treats pure black as transparent in these tiles."
                         if "overview" in doc["assets"] else ""))
    if masks.get("nodata"):
        limits.append(f"{masks['nodata']:,} tiles declare nodata "
                      f"{', '.join(sorted({format(i['properties']['eri:nodata'], 'g') for i in items if i['properties'].get('eri:mask') == 'nodata'}))}. "
                      "GDAL masks them by that value and ignores any alpha band, so true black pixels "
                      "inside the image read as nodata too.")
    if masks.get("internal"):
        limits.append(f"{masks['internal']:,} tiles have 3 bands and an internal mask band, which GDAL "
                      "applies when reading; other software may show the masked collar as black. In the "
                      "2020 tiles sampled, the mask band's own overview levels mark every pixel valid, so "
                      "even GDAL shows the collar black in a reduced-resolution read; treat pure black as "
                      "fill there.")
    if georef.get("transform-only"):
        zones = sorted(z for z in crs if z.startswith("EPSG:269"))
        limits.append(f"{georef['transform-only']:,} tiles carry a geotransform in UTM metres but declare no CRS "
                      f"(`proj:code` null). The UTM zone that places each tile on NOAA's footprint is in "
                      f"`eri:crs_inferred` ({', '.join(zones)}, NAD83). Assign it before use, e.g. "
                      "`gdal_translate -a_srs EPSG:<code>`. The footprints come from NOAA's index.")
    if georef.get("none"):
        limits.append(f"{georef['none']:,} tiles are oblique photos with no geotransform "
                      "(`eri:georeferencing` = none). Their footprints are NOAA's approximate bounding boxes; "
                      "they are not map-projected"
                      + (", and the overview leaves them out." if "overview" in doc["assets"] else
                         ". With no map-projected tile, the event has no overview; its thumbnail draws the "
                         "footprints."))
    srcs = Counter(i["properties"]["eri:date_source"] for i in items)
    if placeholder_dated(items):
        limits.append("Every tile is dated January 1. That is NOAA's placeholder date for this baseline "
                      "collection, not an acquisition date.")
    elif srcs.get("flight-name"):
        limits.append(f"{srcs['flight-name']:,} tiles are not in NOAA's index yet; their date comes from the "
                      "flight folder name (`eri:date_source` = flight-name).")
    if hashed < n:
        limits.append(f"{n - hashed:,} of {n:,} tiles have no `file:checksum` yet. NOAA's ETags are multipart "
                      "hashes, so the sync reads each tile once to compute a sha256 and adds it on a later run.")
    quirk_list = list(limits)  # the agent guide's quirks: data limitations only
    if meta.get("disclaimer"):
        limits.append("NOAA's viewer page states: \"The data provided on this site is for informational and planning "
                      "purposes only. Absolutely no accuracy or completeness guarantee is implied or intended.\"")
    limit_md = "\n".join(f"- {x}" for x in limits)

    cog_claim = (f"-- claim check: every tile is a cloud-optimized GeoTIFF\nSELECT id FROM read_parquet('{url}')\n"
                 "WHERE NOT \"eri:cog\";" if cog == n else
                 f"-- claim check: {n - cog:,} tiles are not cloud-optimized\nSELECT count(*) FROM read_parquet('{url}')\n"
                 f"WHERE NOT \"eri:cog\" HAVING count(*) <> {n - cog};")
    via_md = f"NOAA's viewer for this event: <{via}>." if via else f"NOAA's viewer index: <{VIEWER_INDEX}>."
    kind = meta.get("kind", "event")
    if kind == "pre-event":
        intro = (f"Imagery NOAA's National Geodetic Survey filed under the bucket folder `{prefix}/`, which "
                 "belongs to no single event. NOAA's tutorial for the bucket is titled \"Using Emergency "
                 f"Response and Pre-Event Imagery\" ([PDF]({BIG_DATA_GUIDE})) but does not describe the folder.")
    elif kind == "other":
        intro = f"Imagery NOAA's National Geodetic Survey filed under the bucket folder `{prefix}/`."
    else:
        article = "the " if title[:1].isdigit() else ""
        intro = f"Imagery NOAA's National Geodetic Survey flew after {article}{title} to support emergency response."
        if meta.get("purpose"):
            intro += f" NOAA's viewer page for the event says: \"{meta['purpose']}\""
    gsd_col = ", gsd" if any(i["properties"].get("gsd") for i in items) else ""
    if placeholder_dated(items):
        # Every date is NOAA's January 1 placeholder: nothing orders the tiles.
        point_intro = ("The tiles that cover one point, with their URLs. Every tile carries the same placeholder "
                       "date, so this lists candidates by flight and does not say which is newest:")
        point_order = '"eri:flight", id'
        recipe = f"""## Recipe: the tiles at a point

The dates are NOAA's January 1 placeholder, so they cannot pick the newest tile. List every candidate
and choose by flight (`eri:flight`) or by reading the pixels:

```sql
SELECT id, "eri:flight", assets.image.href AS url{gsd_col}
FROM read_parquet('{url}')
WHERE ST_Intersects(geometry, ST_Point({px}, {py}))
ORDER BY "eri:flight", id;
```"""
    else:
        point_intro = "The tiles that cover one point, newest first, with their URLs:"
        point_order = "datetime DESC"
        recipe = f"""## Recipe: the newest tile at a point

```sql
SELECT id, "eri:flight", datetime, assets.image.href AS url{gsd_col}
FROM read_parquet('{url}')
WHERE ST_Intersects(geometry, ST_Point({px}, {py}))
ORDER BY datetime DESC LIMIT 1;
```"""
    files = [f"- `items.parquet`: the item index (stac-geoparquet), one row per tile: <{url}>"]
    if "overview" in doc["assets"]:
        files.append("- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, "
                     "for browsing only.")
    if "thumbnail" in doc["assets"]:
        files.append(f"- `thumbnail.png`: {doc['assets']['thumbnail']['description'][0].lower()}"
                     f"{doc['assets']['thumbnail']['description'][1:]}")
    files_md = "\n".join(files)
    readme = f"""# {doc['title']}

{nav_markdown(rel_dir + '/collection.json')}

{intro}

This collection holds {n:,} tiles ({human_bytes(total)}) from {len(fs)} flight{'s' if len(fs) > 1 else ''} on
{days} day{'s' if days > 1 else ''} from {starts} to {ends}, within longitude {bbox[0]:.3f} to {bbox[2]:.3f}
and latitude {bbox[1]:.3f} to {bbox[3]:.3f}. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

{chr(10).join(rows)}

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

{files_md}

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('{url}')
GROUP BY 1 ORDER BY 1;
```

{point_intro}

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('{url}')
WHERE ST_Intersects(geometry, ST_Point({px}, {py}))
ORDER BY {point_order};
```

```sql
-- claim check: the index holds {n:,} tiles
SELECT count(*) FROM read_parquet('{url}') HAVING count(*) <> {n};
```

```sql
{cog_claim}
```

## Known limitations

{limit_md}

## License

{LICENSE_TEXT}

## Source and provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division ([program page]({DATA_DOCS})).
The tiles are under `s3://noaa-eri-pds/{prefix}/`. {via_md} This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`{HTTPS_BASE}noaa_eri_stac.parquet`).
"""
    # Named by reference to the year catalog, which assemble.py always
    # rewrites, so a partial rebuild cannot leave this list stale.
    rel_line = (f"The other collections filed under {prefix[:4]} are listed in the [year catalog](../README.md). "
                "A pre-event collection and an event collection join on `geometry` (`ST_Intersects`) for "
                "before-and-after comparisons where both cover a place.")
    quirks = "\n".join(f"- {x}" for x in quirk_list) or "- None beyond the catalog-wide ones."
    agents = f"""# Agent guide: {title}

Read the catalog's [AGENTS.md](../../AGENTS.md) first: it covers what is common to every event. This file
covers what is specific to this one.

## Where to query

- Index: `{url}`. One row per tile. Filter on `"eri:flight"`, `datetime` or `geometry`, then read
  `assets.image.href`.
- Each tile is one GeoTIFF in NOAA's bucket; open it with GDAL over HTTPS (`/vsicurl/`) or S3 without
  credentials (`s3://noaa-eri-pds/...`, us-east-1).

## Join keys

- `id` is unique within this collection only. Use (`collection`, `id`) across events.
- `"eri:flight"` is NOAA's flight folder and the id source of the flight subcatalogs
  (lowercased, `_` to `-`).
- `assets.image.href` minus `{HTTPS_BASE}`, percent-decoded once, is the object key in
  `s3://noaa-eri-pds`. `"eri:etag"` is the key's ETag in the bucket listing.

## Coordinate reference systems here

{chr(10).join(f'- {c}: {k:,} tiles' for c, k in sorted(crs.items()))}

Footprints and bboxes in the index are always WGS 84. A tile's pixels are in the CRS above; reproject before
mixing tiles of different CRSs.

## Quirks of this event

{quirks}

{recipe}

## Related collections

{rel_line}

## Provenance

Listing of `s3://noaa-eri-pds/{prefix}/`, GeoTIFF headers read with GDAL, and dates from NOAA's index
(`eri:date_source`). The `updated` field of collection.json is the last time this event's items changed.
"""
    return readme, agents


# --------------------------------------------------------------------- years

def year_docs(year: str, colls: list[dict]) -> tuple[str, str]:
    rows = ["| Event | Dates | Tiles | Docs |", "|---|---|---:|---|"]
    for c in colls:
        t0, t1 = (d[:10] for d in c["extent"]["temporal"]["interval"][0])
        n = c["assets"]["items"]["table:row_count"]
        rows.append(f"| [{c['title'].split(':')[0]}]({browser_url(f'{year}/{c['id']}/collection.json')}) | "
                    f"{t0} to {t1} | {n:,} | [README](./{c['id']}/README.md) |")
    readme = (f"# {year} events\n\n{nav_markdown(f'{year}/catalog.json')}\n\n"
              f"NOAA emergency response imagery whose bucket folder is filed under {year}, one collection per "
              "folder. The dates are the first and last tile dates of each index; a pre-event collection "
              "dated January 1 carries NOAA's placeholder date, as its README says.\n\n"
              + "\n".join(rows) + "\n\nLicense: U.S. public domain. Source: NOAA National Geodetic Survey "
              "(s3://noaa-eri-pds). See the [catalog README](../README.md).\n")
    agents = (f"# Agent guide: {year}\n\nA grouping catalog. Read the catalog's [AGENTS.md](../AGENTS.md) and the "
              "collection's own AGENTS.md. Collections here: "
              + ", ".join(f"`{c['id']}`" for c in colls) + ".\n")
    return readme, agents


# ---------------------------------------------------------------------- root

BLOCK = re.compile(r"(<!-- assemble:events:begin -->\n).*?(<!-- assemble:events:end -->)", re.S)


def write_root_tables(colls: list[dict]) -> None:
    colls = sorted(colls, key=lambda c: c["extent"]["temporal"]["interval"][0][0])
    rows = ["| Year | Event | Dates | Tiles | Size | COG tiles |", "|---|---|---|---:|---:|---:|"]
    total_n = total_b = 0
    for c in colls:
        year = c["eri:prefix"][:4]
        t0, t1 = (d[:10] for d in c["extent"]["temporal"]["interval"][0])
        n = c["assets"]["items"]["table:row_count"]
        size = c.get("eri:bytes", 0)
        total_n += n
        total_b += size
        rows.append(f"| {year} | [{c['title'].split(':')[0]}]({browser_url(f'{year}/{c['id']}/collection.json')}) | "
                    f"{t0} to {t1} | {n:,} | {human_bytes(size)} | {c.get('eri:cog_tiles', 0):,} |")
    rows.append(f"| | **{len(colls)} events** | | **{total_n:,}** | **{human_bytes(total_b)}** | |")
    table = "\n".join(rows) + "\n"
    path = CATALOG / "README.md"
    text = path.read_text()
    if not BLOCK.search(text):
        raise SystemExit("catalog/README.md has no assemble:events block")
    new = BLOCK.sub(lambda m: m.group(1) + table + m.group(2), text)
    if new != text:
        path.write_text(new)
