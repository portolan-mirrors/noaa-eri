#!/usr/bin/env python3
"""Write the catalog tree from the item indexes.

Layout (all paths under catalog/):

    catalog.json                         root, tracked; children are the years
    <year>/catalog.json                  one per year, tracked
    <year>/<event>/collection.json       one collection per event, tracked
    <year>/<event>/README.md, AGENTS.md  generated, tracked
    <year>/<event>/thumbnail.png         tools/thumbnail.py, tracked
    <year>/<event>/items.parquet         stac-geoparquet mirror, published, not tracked
    <year>/<event>/overview.tif          tools/overview.py, published, not tracked
    <year>/<event>/<flight>/catalog.json                    one per NOAA flight folder
    <year>/<event>/<flight>/<cell>/catalog.json             a grid cell of that flight
    <year>/<event>/<flight>/<cell>/<item>/<item>.json       one item per tile

The flight and cell catalogs and the item JSON are generated and not tracked
(.gitignore); CI rebuilds them from the published items.parquet with
--from-published. Cells keep every catalog under 20 items (PTL-CAT-001): each
event gets the coarsest square grid, from 1/4 to 1/256 degree, on which no
cell of any flight holds more than 19 tiles.

Run:
  .venv/bin/python tools/assemble.py [--events id,id]     from work/items
  .venv/bin/python tools/assemble.py --from-published      from the published indexes (CI)
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import http.client
import json
import math
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import rustac

import docs_gen
import overview
import thumbnail
from eri_common import CATALOG, EVENTS_FILE, committed_clean, ITEMS_DIR, OVERVIEW_DIR, WORK, event_year, flight_id
from eri_site import (LICENSE_LINKS, PORTOLAN_SCHEMA, PROVIDERS, ROOT_TITLE, dump, nav_links,
                      public_url, write_text)

MAX_PER_CELL = 19
GRID_STEPS = (4, 8, 16, 32, 64, 128, 256)
NOW = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
COG_TYPE = "image/tiff; application=geotiff; profile=cloud-optimized"
PARQUET_TYPE = "application/vnd.apache.parquet"
OWNED_COLLECTION_RELS = {"root", "parent", "child", "describedby", "agents", "license", "via",
                         "derived_from", "alternate", "vcs", "issues", "about"}

COLLECTION_EXTENSIONS = [
    PORTOLAN_SCHEMA,
    "https://stac-extensions.github.io/item-assets/v1.0.0/schema.json",
    "https://stac-extensions.github.io/projection/v2.0.0/schema.json",
    "https://stac-extensions.github.io/file/v2.1.0/schema.json",
    "https://stac-extensions.github.io/table/v1.2.0/schema.json",
]


# ------------------------------------------------------------------ helpers

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return "1220" + h.hexdigest()


def file_fields(path: Path) -> dict:
    return {"file:size": path.stat().st_size, "file:checksum": sha256_file(path)}


def centroid(item: dict) -> tuple[float, float]:
    w, s, e, n = item["bbox"]
    return (w + e) / 2, (s + n) / 2


def grid_step(items: list[dict]) -> int:
    """The coarsest grid (cells per degree) with at most MAX_PER_CELL tiles per flight cell."""
    for k in GRID_STEPS:
        counts: dict = defaultdict(int)
        for it in items:
            x, y = centroid(it)
            counts[(it["properties"]["eri:flight"], math.floor(x * k), math.floor(y * k))] += 1
        if max(counts.values()) <= MAX_PER_CELL:
            return k
    return GRID_STEPS[-1]


def cell_id(x: float, y: float, k: int) -> str:
    """Lower-left corner of the cell, e.g. n29.5625-w085.0625 on a 1/16 degree grid."""
    digits = len(f"{1 / k}".split(".")[1])
    cx, cy = math.floor(x * k) / k, math.floor(y * k) / k
    lat = f"{'n' if cy >= 0 else 's'}{abs(cy):0{3 + digits}.{digits}f}"
    lon = f"{'e' if cx >= 0 else 'w'}{abs(cx):0{4 + digits}.{digits}f}"
    return f"{lat}-{lon}"


def union_bbox(items: list[dict]) -> list[float]:
    return [min(i["bbox"][0] for i in items), min(i["bbox"][1] for i in items),
            max(i["bbox"][2] for i in items), max(i["bbox"][3] for i in items)]


def signature(items: list[dict]) -> str:
    """Hash of every published field of every item, to detect any change."""
    h = hashlib.sha256()
    for it in sorted(items, key=lambda i: i["id"]):
        h.update(json.dumps(it, sort_keys=True, default=str).encode())
    return h.hexdigest()


def load_json(path: Path) -> dict | None:
    return json.loads(path.read_text()) if path.exists() else None


def upsert_links(doc: dict, owned: set[str], new: list[dict]) -> None:
    """Replace the links this script owns and keep every other link."""
    doc["links"] = [link for link in doc.get("links", []) if link.get("rel") not in owned] + new


# --------------------------------------------------------- subcatalog writer

def subcatalog(path: Path, cid: str, title: str, description: str, rel: str, depth: int,
               parent_title: str, children: list[dict], readme: str, agents: str) -> None:
    up = "../" * depth
    doc = {
        "type": "Catalog",
        "stac_version": "1.1.0",
        "stac_extensions": [PORTOLAN_SCHEMA],
        "id": cid,
        "title": title,
        "description": description,
        "links": [
            {"rel": "root", "href": f"{up}catalog.json", "type": "application/json", "title": ROOT_TITLE},
            {"rel": "parent", "href": "../" + ("collection.json" if parent_title.startswith("collection:") else "catalog.json"),
             "type": "application/json", "title": parent_title.removeprefix("collection:")},
            {"rel": "describedby", "href": "./README.md", "type": "text/markdown", "title": "README"},
            {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown", "title": "Agent guide"},
            *LICENSE_LINKS,
            *children,
            *nav_links(rel),
        ],
    }
    dump(path / "catalog.json", doc)
    write_text(path / "README.md", readme)
    write_text(path / "AGENTS.md", agents)


# ------------------------------------------------------------ event subtree

def write_event_tree(event_dir: Path, rel_dir: str, coll_title: str, items: list[dict], k: int) -> dict:
    """Flight and cell catalogs plus item JSON. Returns per-flight stats."""
    for child in event_dir.iterdir() if event_dir.exists() else []:
        if child.is_dir():
            shutil.rmtree(child)
    flights: dict[str, list[dict]] = defaultdict(list)
    for it in items:
        flights[it["properties"]["eri:flight"]].append(it)
    stats = {}
    for flight, f_items in sorted(flights.items()):
        fid = flight_id(flight)
        f_dir = event_dir / fid
        cells: dict[str, list[dict]] = defaultdict(list)
        for it in f_items:
            cells[cell_id(*centroid(it), k)].append(it)
        cell_links = []
        for cid, c_items in sorted(cells.items()):
            c_dir = f_dir / cid
            item_links = []
            for it in sorted(c_items, key=lambda i: i["id"]):
                iid = it["id"]
                doc = dict(it)
                doc["links"] = [
                    {"rel": "root", "href": "../../../../../catalog.json", "type": "application/json", "title": ROOT_TITLE},
                    {"rel": "parent", "href": "../catalog.json", "type": "application/json", "title": f"Cell {cid}"},
                    {"rel": "collection", "href": "../../../collection.json", "type": "application/json", "title": coll_title},
                ]
                dump(c_dir / iid / f"{iid}.json", doc)
                item_links.append({"rel": "item", "href": f"./{iid}/{iid}.json", "type": "application/geo+json",
                                   "title": f"Tile {iid}"})
            readme, agents = docs_gen.cell_docs(coll_title, flight, cid, k, c_items, f"{rel_dir}/{fid}/{cid}")
            subcatalog(c_dir, cid, f"{flight}, cell {cid}",
                       f"{len(c_items)} tiles of NOAA flight {flight} ({coll_title}) whose centres fall in the "
                       f"1/{k} degree cell with lower-left corner {cid}.",
                       f"{rel_dir}/{fid}/{cid}/catalog.json", 4, f"Flight {flight}", item_links,
                       readme, agents)
            cell_links.append({"rel": "child", "href": f"./{cid}/catalog.json", "type": "application/json",
                               "title": f"Cell {cid} ({len(c_items)} tiles)"})
        stats[flight] = docs_gen.flight_stats(f_items)
        readme, agents = docs_gen.flight_docs(coll_title, flight, stats[flight], len(cells), k,
                                              f"{rel_dir}/{fid}")
        subcatalog(f_dir, fid, f"{coll_title}: flight {flight}",
                   f"NOAA flight folder {flight}: {len(f_items)} tiles in {len(cells)} grid cells of 1/{k} degree.",
                   f"{rel_dir}/{fid}/catalog.json", 3, f"collection:{coll_title}", cell_links, readme, agents)
    return stats


def write_items_parquet(path: Path, items: list[dict]) -> None:
    rows = []
    for it in sorted(items, key=lambda i: (i["properties"]["eri:flight"], i["id"])):
        r = dict(it)
        r["links"] = []
        rows.append(r)
    tmp = path.with_suffix(".parquet.part")

    async def go():
        await rustac.write(str(tmp), rows, format="geoparquet", parquet_compression="zstd(3)")

    asyncio.run(go())
    tmp.replace(path)


def read_items_parquet(path: Path) -> list[dict]:
    async def go():
        return await rustac.read(str(path))

    return asyncio.run(go())["features"]


# --------------------------------------------------------------- collection

def published_assets(remote: dict | None) -> dict:
    return (remote or {}).get("assets", {})


def overview_description(res: float, width: int, height: int, placeholder: bool) -> str:
    order = ("stacked by item id: every date here is NOAA's January 1 placeholder, so the order says nothing "
             "about which flight is newer" if placeholder else "latest flight on top")
    return (f"Every map-projected tile of the event, read from the tiles' internal overviews and mosaicked at "
            f"{res:.6f} degree ({width} x {height} pixels), {order}, then each colour band stretched to its "
            "own 2nd to 98th percentile (NOAA's frames are dark and low in contrast). A browsing aid, not "
            "for measurement or colour: use the tiles.")


def described(asset: dict | None, placeholder: bool) -> dict | None:
    """A reused overview asset with its description written by this code."""
    if not asset:
        return asset
    h, w = asset["proj:shape"]
    return {**asset, "description": overview_description(asset["proj:transform"][0], w, h, placeholder)}


def overview_asset(eid: str, event_dir: Path, existing: dict | None, projected: bool,
                   published_doc: dict | None, placeholder: bool) -> dict | None:
    """The overview asset. existing is the tracked collection.json. For an
    event rebuilt from its publication, published_doc is the published
    collection.json, whose overview verify_publication() checked against
    the published bytes: its asset is used, never the tracked one."""
    tif = OVERVIEW_DIR / f"{eid}.tif"
    meta = load_json(OVERVIEW_DIR / f"{eid}.json")
    target = event_dir / "overview.tif"
    if not projected:
        return None  # oblique photos only: nothing to show, whatever work/ holds
    if published_doc is not None:
        # The published overview, never a local one, which may come from a
        # newer tile set than the published index.
        target.unlink(missing_ok=True)
        return described(published_assets(published_doc).get("overview"), placeholder)
    now = overview.tiles_signature(overview.load_tiles(eid))
    current = tif.exists() and meta and meta.get("tiles_signature") == now
    kept = published_assets(existing).get("overview")
    kept_ok = bool(kept) and kept.get("eri:tiles_signature") == now
    if not current and not (kept_ok and target.exists() and file_fields(target)["file:checksum"]
                            == kept.get("file:checksum")):
        # A local overview of another tile set (or none): never publish it.
        # A file that is exactly the tracked, current asset is kept.
        target.unlink(missing_ok=True)
    if current:
        if not target.exists() or target.stat().st_size != tif.stat().st_size or sha256_file(target) != sha256_file(tif):
            shutil.copyfile(tif, target)
        w, s, e, n = meta["bbox"]
        res = meta["resolution_deg"]
        return {
            "href": "./overview.tif",
            "type": COG_TYPE,
            "title": "Overview mosaic (RGBA COG, WGS 84)",
            "description": overview_description(res, meta["width"], meta["height"], placeholder),
            "roles": ["visual", "overview"],
            "start_datetime": f"{meta['start'][:10]}T00:00:00Z",
            "end_datetime": f"{meta['end'][:10]}T23:59:59Z",
            "proj:code": "EPSG:4326",
            "proj:shape": [meta["height"], meta["width"]],
            "proj:transform": [res, 0.0, w, 0.0, -res, n],
            # overview.py --skip-published compares this with the current tiles
            "eri:tiles_signature": meta["tiles_signature"],
            **file_fields(tif),
        }
    # No current local overview: keep the tracked one (the sync skips
    # unchanged events) only if it was drawn from the current tiles.
    return described(kept, placeholder) if kept_ok else None


def item_assets_template(items: list[dict]) -> dict:
    """What every item's image asset shares: the type when all agree, and the
    roles all of them carry (an oblique photo has no visual role)."""
    assets = [i["assets"]["image"] for i in items]
    types = {a.get("type") for a in assets}
    roles = set.intersection(*(set(a.get("roles", [])) for a in assets))
    template = {
        "title": "Imagery tile (GeoTIFF)",
        "description": "One NOAA tile, linked in place in s3://noaa-eri-pds. The media type says whether it is cloud-optimized.",
        "roles": [r for r in ("data", "visual", "source") if r in roles],
    }
    if len(types) == 1:
        template["type"] = types.pop()
    return {"image": template}


def thumbnail_asset(eid: str, event_dir: Path, items: list[dict], existing: dict | None,
                    projected: bool) -> dict | None:
    """The thumbnail asset for an event built from work/items, checked
    before anything of the event is written. The image must show the
    current tiles: thumbnail.py drew it from them (its stamp records them
    and the image's checksum), or it is the committed image, unmodified,
    and the committed collection.json records the same tiles."""
    thumb = event_dir / "thumbnail.png"
    if not thumb.exists():
        return None
    stamp_path = OVERVIEW_DIR / f"{eid}.thumbnail.json"
    png = file_fields(thumb)["file:checksum"]
    old = published_assets(existing).get("thumbnail") or {}
    committed = committed_clean(thumb, event_dir / "collection.json")
    if projected:
        now = overview.tiles_signature(overview.load_tiles(eid))
        current = thumbnail.stamp_holds(stamp_path, thumb, "tiles_signature", now) or (
            committed and old.get("file:checksum") == png
            and published_assets(existing).get("overview", {}).get("eri:tiles_signature") == now)
    else:
        now = thumbnail.footprints(eid)[1]
        current = thumbnail.stamp_holds(stamp_path, thumb, "footprints_signature", now) or (
            committed and old.get("file:checksum") == png and old.get("eri:footprints_signature") == now)
    if not current:
        sys.exit(f"{eid}: thumbnail.png was not drawn from the current tiles; run tools/overview.py and "
                 "tools/thumbnail.py, or restore it with git. Nothing of this event was written.")
    asset = {
        "href": "./thumbnail.png", "type": "image/png", "title": "Thumbnail",
        "description": ("The overview over a basemap, framed 3:2, with an orange halo around the imagery so "
                        "that thin flight lines show." if projected else
                        "The footprints of the tiles (NOAA's approximate boxes for oblique photos) over a "
                        "basemap, framed 3:2."),
        "roles": ["thumbnail"], **file_fields(thumb)}
    if not projected:
        # thumbnail.py compares this with the current footprints, so a
        # runner with no work/overviews does not redraw an unchanged image.
        asset["eri:footprints_signature"] = now
    return asset


def previous_updated(existing: dict | None, sig: str, rel: str, published: dict | None = None) -> str:
    """updated for a collection with items signature sig: kept from the
    tracked collection, or else from the published one (a retry after a
    failed commit publishes the same items again), if either records sig;
    otherwise now. A collection never published (404) is new; any other
    failure to read it stops the build rather than restamp it."""
    if existing and existing.get("eri:items_signature") == sig:
        return existing["updated"]
    if published is None:
        err = None
        for attempt in range(3):
            try:
                published = published_json(rel)
                break
            except urllib.error.HTTPError as exc:
                if exc.code == 404:
                    return NOW
                err = exc
            except (urllib.error.URLError, OSError, ValueError, http.client.HTTPException) as exc:
                err = exc  # unreachable, cut short or not JSON: retried
            time.sleep(5 * (attempt + 1))
        else:
            sys.exit(f"cannot read the published {rel} ({err}); retry when data.source.coop answers")
    return published["updated"] if published.get("eri:items_signature") == sig else NOW


def write_collection(prefix: str, meta: dict, items: list[dict], published_doc: dict | None) -> dict:
    """published_doc: the verified published collection.json when the event
    is rebuilt from its publication, else None."""
    from_published = published_doc is not None
    eid = items[0]["collection"]
    year = event_year(prefix)
    rel_dir = f"{year}/{eid}"
    event_dir = CATALOG / year / eid
    event_dir.mkdir(parents=True, exist_ok=True)
    existing = load_json(event_dir / "collection.json")
    title = meta.get("title") or prefix.replace("_", " ")
    parquet = event_dir / "items.parquet"
    projected = any(i["properties"].get("eri:georeferencing") != "none" for i in items)
    # Checked first: a rejected thumbnail leaves the event as it was.
    thumb_asset = None if from_published else thumbnail_asset(eid, event_dir, items, existing, projected)
    if not from_published:
        # The tree is written from the rows read back, so the item JSON and
        # the mirror hold the same values, and CI's --from-published rebuild
        # reproduces this run byte for byte.
        write_items_parquet(parquet, items)
        items = read_items_parquet(parquet)
    k = grid_step(items)
    flight_stats = write_event_tree(event_dir, rel_dir, title, items, k)
    sig = signature(items)
    updated = previous_updated(existing, sig, f"{rel_dir}/collection.json", published_doc)

    dts = sorted(i["properties"]["datetime"] for i in items)
    bbox = union_bbox(items)
    props = [i["properties"] for i in items]

    def distinct(field):
        return sorted({p.get(field) for p in props if p.get(field) is not None}, key=str)

    gsds = [p["gsd"] for p in props if p.get("gsd")]
    assets = {
        "items": {
            "href": "./items.parquet",
            "type": PARQUET_TYPE,
            "title": "Item index (stac-geoparquet)",
            "description": "Every item of this collection, one row per tile, in stac-geoparquet. "
                           "Query this file rather than crawling the item JSON.",
            "roles": ["collection-mirror"],
            "table:row_count": len(items),
            "table:primary_geometry": "geometry",
            "table:columns": docs_gen.items_columns(parquet, docs_gen.placeholder_dated(items)),
            **file_fields(parquet),
        },
    }
    ov = overview_asset(eid, event_dir, existing, projected, published_doc, docs_gen.placeholder_dated(items))
    if not ov:
        (event_dir / "overview.tif").unlink(missing_ok=True)
    if ov:
        assets["overview"] = ov
    if from_published:
        # The tracked image, which verify_publication() checked is the
        # published one.
        if "thumbnail" in published_assets(existing):
            assets["thumbnail"] = existing["assets"]["thumbnail"]
    elif thumb_asset:
        assets["thumbnail"] = thumb_asset

    via = meta.get("viewer") or "https://storms.ngs.noaa.gov/"
    links = [
        {"rel": "root", "href": "../../catalog.json", "type": "application/json", "title": ROOT_TITLE},
        {"rel": "parent", "href": "../catalog.json", "type": "application/json", "title": f"{year} events"},
        {"rel": "describedby", "href": "./README.md", "type": "text/markdown", "title": "Collection README"},
        {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown", "title": "Collection agent guide"},
        *LICENSE_LINKS,
        {"rel": "via", "href": via, "type": "text/html", "title": f"NOAA imagery viewer for {title}"},
        {"rel": "derived_from", "href": f"https://noaa-eri-pds.s3.amazonaws.com/index.html#{prefix}/",
         "type": "text/html", "title": f"NOAA bucket folder {prefix}/"},
        *[{"rel": "child", "href": f"./{flight_id(f)}/catalog.json", "type": "application/json",
           "title": f"Flight {f} ({s['tiles']:,} tiles)"} for f, s in sorted(flight_stats.items())],
        *nav_links(f"{rel_dir}/collection.json"),
    ]
    doc = existing or {}
    doc.update({
        "type": "Collection",
        "stac_version": "1.1.0",
        "stac_extensions": COLLECTION_EXTENSIONS,
        "id": eid,
        "title": f"{title}: NOAA emergency response imagery",
        "description": docs_gen.collection_description(prefix, title, meta, items, flight_stats),
        "keywords": ["aerial imagery", "orthoimagery", "emergency response", "NOAA", meta.get("kind", "event")],
        "license": "other",
        "providers": PROVIDERS,
        "extent": {"spatial": {"bbox": [bbox]},
                   "temporal": {"interval": [[dts[0], dts[-1]]]}},
        "summaries": {
            "eri:flight": sorted(flight_stats),
            "eri:georeferencing": distinct("eri:georeferencing"),
            "eri:cog": distinct("eri:cog"),
            "eri:compression": distinct("eri:compression"),
            "proj:code": distinct("proj:code") or [None],
            **({"gsd": {"minimum": min(gsds), "maximum": max(gsds)}} if gsds else {}),
        },
        "item_assets": item_assets_template(items),
        "assets": assets,
        "updated": updated,
        "eri:prefix": prefix,
        "eri:grid": f"1/{k} degree",
        "eri:bytes": sum(i["assets"]["image"]["file:size"] for i in items),
        "eri:cog_tiles": sum(bool(p.get("eri:cog")) for p in props),
        "eri:items_signature": sig,
    })
    if "proj:code" in doc["summaries"] and doc["summaries"]["proj:code"] == [None]:
        doc["summaries"].pop("proj:code")
    upsert_links(doc, OWNED_COLLECTION_RELS, links)
    # stable key order for reviewable diffs
    order = ["type", "stac_version", "stac_extensions", "id", "title", "description", "keywords", "license",
             "providers", "extent", "summaries", "item_assets", "assets", "links", "updated",
             "eri:prefix", "eri:grid", "eri:bytes", "eri:cog_tiles", "eri:items_signature"]
    doc = {key: doc[key] for key in order if key in doc} | {k2: v for k2, v in doc.items() if k2 not in order}
    dump(event_dir / "collection.json", doc)
    readme, agents = docs_gen.collection_docs(prefix, title, meta, doc, items, flight_stats, rel_dir)
    write_text(event_dir / "README.md", readme)
    write_text(event_dir / "AGENTS.md", agents)
    return doc


# ------------------------------------------------------------ years and root

def write_years_and_root(events: dict) -> None:
    # A year whose last collection was removed keeps no catalog of its own.
    for year_dir in CATALOG.glob("[0-9][0-9][0-9][0-9]"):
        if not any(year_dir.glob("*/collection.json")):
            for name in ("catalog.json", "README.md", "AGENTS.md"):
                (year_dir / name).unlink(missing_ok=True)
    colls = []
    for path in sorted(CATALOG.glob("[0-9][0-9][0-9][0-9]/*/collection.json")):
        colls.append(json.loads(path.read_text()))
    by_year: dict[str, list[dict]] = defaultdict(list)
    for c in colls:
        by_year[c["eri:prefix"][:4]].append(c)
    year_links = []
    newest = max((c["updated"] for c in colls), default=NOW)
    for year, cs in sorted(by_year.items()):
        cs.sort(key=lambda c: c["extent"]["temporal"]["interval"][0][0])
        children = [{"rel": "child", "href": f"./{c['id']}/collection.json", "type": "application/json",
                     "title": c["title"]} for c in cs]
        readme, agents = docs_gen.year_docs(year, cs)
        doc = {
            "type": "Catalog", "stac_version": "1.1.0", "stac_extensions": [PORTOLAN_SCHEMA],
            "id": year, "title": f"{year} events",
            "description": f"NOAA emergency response imagery filed under {year}: "
                           + "; ".join(c["title"].split(":")[0] for c in cs) + ".",
            "links": [
                {"rel": "root", "href": "../catalog.json", "type": "application/json", "title": ROOT_TITLE},
                {"rel": "parent", "href": "../catalog.json", "type": "application/json", "title": ROOT_TITLE},
                {"rel": "describedby", "href": "./README.md", "type": "text/markdown", "title": "README"},
                {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown", "title": "Agent guide"},
                *LICENSE_LINKS, *children, *nav_links(f"{year}/catalog.json"),
            ],
            "updated": max(c["updated"] for c in cs),
        }
        dump(CATALOG / year / "catalog.json", doc)
        write_text(CATALOG / year / "README.md", readme)
        write_text(CATALOG / year / "AGENTS.md", agents)
        year_links.append({"rel": "child", "href": f"./{year}/catalog.json", "type": "application/json",
                           "title": f"{year} ({len(cs)} event{'s' if len(cs) > 1 else ''})"})
    root_path = CATALOG / "catalog.json"
    root = json.loads(root_path.read_text())
    upsert_links(root, {"child", "alternate", "vcs", "issues", "about"},
                 [*year_links, *[link for link in root.get("links", []) if link.get("rel") == "child"
                                 and not link["href"].startswith("./2")], *nav_links("catalog.json")])
    root["updated"] = newest
    dump(root_path, root)
    docs_gen.write_root_tables(colls)


# --------------------------------------------------------------------- main

def download(url: str, target: Path) -> Path:
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(target.name + ".part")
    with urllib.request.urlopen(url, timeout=300) as r, tmp.open("wb") as fh:
        shutil.copyfileobj(r, fh)
    tmp.replace(target)
    return target


STAGE = WORK / "published"


def published_json(rel: str) -> dict:
    with urllib.request.urlopen(public_url(rel), timeout=60) as r:
        return json.load(r)


def verify_publication(eid: str, year: str, strict: bool) -> tuple[Path, dict]:
    """Check an event's publication before anything under catalog/ is
    written; return its staged index.

    Always: the committed collection.json and thumbnail.png are unmodified,
    the committed thumbnail.png has the checksum the committed collection
    records, and the published items.parquet, overview.tif and thumbnail.png
    have the checksums the published collection.json records (publish.py
    uploads files one by one, so a failed publish can leave a mix).

    strict (the weekly drift check): the published collection.json also
    equals the committed one. A pull request that edits metadata differs
    from the publication by design, so CI leaves this out and rebuilds the
    metadata over the verified published data. Returns the staged index
    and the published collection.json. Only --from-published uses this; it
    publishes nothing."""
    rel = f"{year}/{eid}"
    event_dir = CATALOG / year / eid

    def fail(why: str):
        sys.exit(f"{eid}: {why}; cannot rebuild it from its publication")

    tracked_files = [event_dir / "collection.json", event_dir / "thumbnail.png"]
    if subprocess.run(["git", "ls-files", "--error-unmatch", str(tracked_files[0])], cwd=CATALOG,
                      capture_output=True).returncode:
        fail("its collection.json is not committed")
    dirty = subprocess.run(["git", "status", "--porcelain", "--", *map(str, tracked_files)], cwd=CATALOG,
                           capture_output=True, text=True, check=True).stdout.strip()
    if dirty:
        fail(f"uncommitted changes to its collection.json or thumbnail.png:\n{dirty}")
    tracked = json.loads(tracked_files[0].read_text())
    published = published_json(f"{rel}/collection.json")
    if strict and published != tracked:
        fail("the published collection.json differs from the committed one")
    stage = STAGE / eid
    shutil.rmtree(stage, ignore_errors=True)
    assets = published.get("assets", {})
    for key, name in (("items", "items.parquet"), ("overview", "overview.tif"), ("thumbnail", "thumbnail.png")):
        if key not in assets:
            continue
        got = file_fields(download(public_url(f"{rel}/{name}"), stage / name))["file:checksum"]
        if got != assets[key].get("file:checksum"):
            fail(f"the published {name} does not match the published collection.json (a partial publish?)")
    own = tracked.get("assets", {}).get("thumbnail")
    if own and file_fields(tracked_files[1])["file:checksum"] != own.get("file:checksum"):
        fail("the committed thumbnail.png does not match the committed collection.json")
    return stage / "items.parquet", published


def published_inventory() -> set[str]:
    """year/event-id of every collection the published root and year catalogs
    link; empty before the first publish."""
    out = set()
    try:
        root = published_json("catalog.json")
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return out
        raise
    for link in root.get("links", []):
        if link.get("rel") != "child":
            continue
        year = link["href"].strip("./").split("/")[0]
        for c in published_json(f"{year}/catalog.json").get("links", []):
            if c.get("rel") == "child":
                out.add(f"{year}/{c['href'].strip('./').split('/')[0]}")
    return out


def adopt_published(eid: str, year: str, staged: Path) -> Path:
    target = CATALOG / year / eid / "items.parquet"
    shutil.copyfile(staged, target)
    return target


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--events", help="comma-separated collection ids to rebuild (default: all)")
    ap.add_argument("--from-published", action="store_true",
                    help="rebuild every tracked collection from its published items.parquet")
    ap.add_argument("--strict", action="store_true",
                    help="with --from-published: the published collections must equal the committed ones, "
                         "and the published root must list exactly the committed events")
    args = ap.parse_args()
    events = json.loads(EVENTS_FILE.read_text())
    tracked = {}
    if args.from_published:
        # A committed collection deleted in the working tree would drop out
        # of the glob below, and so out of the links: refuse it instead.
        # From HEAD, so a staged deletion (git rm) counts as missing too.
        committed = subprocess.run(["git", "ls-tree", "-r", "--name-only", "HEAD", "--", "."],
                                   cwd=CATALOG, capture_output=True, text=True, check=True).stdout.split()
        committed = [c for c in committed if len(Path(c).parts) == 3 and Path(c).name == "collection.json"
                     and Path(c).parts[0].isdigit()]
        gone = [c for c in committed if not (CATALOG / c).exists()]
        if gone:
            sys.exit(f"committed collections missing from the working tree: {', '.join(gone)}; "
                     "restore them with git, or commit their removal")
    for path in sorted(CATALOG.glob("[0-9][0-9][0-9][0-9]/*/collection.json")):
        c = json.loads(path.read_text())
        tracked[c["id"]] = (c["eri:prefix"], path.parent.parent.name)
    # (prefix, items file, published collection.json or None): published
    # sources keep the downloaded file as the mirror and are not rewritten.
    sources: list[tuple[str, Path, dict | None]] = []
    fallback: list[str] = []
    if args.from_published:
        fallback = list(tracked)
    else:
        wanted = set(args.events.split(",")) if args.events else None
        for path in sorted(ITEMS_DIR.glob("*.parquet")):
            if wanted and path.stem not in wanted:
                continue
            first = duckdb.sql(f"select \"eri:event\" from '{path}' limit 1").fetchall()[0][0]
            sources.append((first, path, None))
    # Every publication is checked before any event is written.
    committed_set = {f"{year}/{eid}" for eid, (_prefix, year) in tracked.items()}
    if args.from_published and args.strict:
        live = published_inventory()
        if live != committed_set:
            sys.exit("the published catalog and git list different events: published only: "
                     f"{sorted(live - committed_set) or 'none'}; committed only: {sorted(committed_set - live) or 'none'}")
    checked = {eid: verify_publication(eid, tracked[eid][1], args.strict) for eid in fallback}
    sources += [(tracked[eid][0], adopt_published(eid, tracked[eid][1], checked[eid][0]), checked[eid][1])
                for eid in fallback]
    if not sources:
        sys.exit("nothing to assemble")
    for prefix, path, published in sources:
        items = read_items_parquet(path)
        doc = write_collection(prefix, events.get(prefix, {}), items, published)
        print(f"{doc['id']}: {len(items):,} items, grid {doc['eri:grid']}"
              f"{' (from the published index)' if published is not None else ''}", flush=True)
    write_years_and_root(events)
    (WORK / "assemble.done").parent.mkdir(parents=True, exist_ok=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
