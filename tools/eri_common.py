"""Paths, upstream locations and naming rules shared by the tools.

The upstream is NOAA's public bucket ``s3://noaa-eri-pds`` (us-east-1), read
anonymously. Nothing here needs credentials.
"""
from __future__ import annotations

import os
import subprocess
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
# ERI_WORK and ERI_TILE_BASE exist for tests/test_tools.py, which runs the
# shard tools against a temporary directory and a local HTTP server. Leave
# both unset for real runs.
WORK = Path(os.environ.get("ERI_WORK") or ROOT / "work")
CATALOG = ROOT / "catalog"
EVENTS_FILE = ROOT / "tools" / "events.json"

LISTING = WORK / "listing" / "objects.parquet"
PROBE_DIR = WORK / "probe"
CHECKSUM_DIR = WORK / "checksums"
ITEMS_DIR = WORK / "items"
OVERVIEW_DIR = WORK / "overviews"
UPSTREAM_INDEX = WORK / "upstream" / "noaa_eri_stac.parquet"

BUCKET = "noaa-eri-pds"
BUCKET_REGION = "us-east-1"
HTTPS_BASE = f"https://{BUCKET}.s3.amazonaws.com/"
UPSTREAM_INDEX_URL = HTTPS_BASE + "noaa_eri_stac.parquet"
# Where the shard tools read tile bytes and headers from.
TILE_BASE = os.environ.get("ERI_TILE_BASE") or HTTPS_BASE

PUBLIC_BASE = "https://data.source.coop/portolan-mirrors/noaa-eri"
STATE_BASE = PUBLIC_BASE + "/sync"

# An imagery tile is a GeoTIFF exactly two levels below the event prefix:
# <event>/<flight>/<tile>.tif. That rule reproduces NOAA's own stac-geoparquet
# index key for key (273,390 of 273,390 at the first build) and also finds
# the tiles of events the index does not list yet. It excludes the per-flight
# mosaic <event>/<flight>/<flight>.tif, the raw/ frames and the ortho-cogs/
# copies, which are deeper or named after the flight.
TILE_KEY = re.compile(r"^(?P<event>[^/]+)/(?P<flight>[^/]+)/(?P<stem>[^/]+)\.tif$")
EVENT_PREFIX = re.compile(r"^(?P<year>\d{4})_(?P<name>[A-Za-z0-9_]+)$")


def tile_parts(key: str) -> tuple[str, str, str] | None:
    """(event, flight, stem) for an imagery tile key, else None."""
    m = TILE_KEY.match(key)
    if not m or m["stem"] == m["flight"]:
        return None
    return m["event"], m["flight"], m["stem"]


def event_id(prefix: str) -> str:
    """The collection id for an upstream event prefix: the name, then the year.

    2024_Hurricane_Helene -> hurricane-helene-2024. Lowercase and hyphens,
    and the year last because a collection id must start with a letter
    (rashid PTL-COL-003).
    """
    year = event_year(prefix)
    name = re.sub(r"[^a-z0-9]+", "-", prefix[len(year):].lower()).strip("-")
    return f"{name}-{year}"


def id_year(eid: str) -> str:
    """The year of a collection id: hurricane-helene-2024 -> 2024."""
    return eid[-4:]


def event_year(prefix: str) -> str:
    m = EVENT_PREFIX.match(prefix)
    if not m:
        raise ValueError(f"event prefix {prefix!r} does not start with a year")
    return m["year"]


def flight_id(flight: str) -> str:
    """The subcatalog id for an upstream flight folder: 20240927a_RGB -> 20240927a-rgb."""
    return re.sub(r"[^a-z0-9]+", "-", flight.lower()).strip("-")


def item_id(stem: str) -> str:
    """The item id for a tile file stem, lowercased (ids are unique per event)."""
    return re.sub(r"[^a-z0-9._-]+", "-", stem.lower()).strip("-")


def href(key: str) -> str:
    """The public URL of an object: what the catalog links to."""
    return HTTPS_BASE + quote(key, safe="/")


def tile_url(key: str) -> str:
    """Where the shard tools read an object from (href unless testing)."""
    return TILE_BASE + quote(key, safe="/")


def probe_source(con, directory: Path = PROBE_DIR) -> str:
    """SQL for every probe row under directory, with a mask column even when
    every file predates it (as null, so those rows count as not probed)."""
    glob = f"read_parquet('{directory}/*.parquet', union_by_name = true, filename = true)"
    cols = {r[0] for r in con.sql(f"describe select * from {glob}").fetchall()}
    return glob if "mask" in cols else f"(select *, null::varchar as mask from {glob})"


def committed_clean(*paths: Path) -> bool:
    """True when each path is in HEAD and unmodified in the working tree."""
    for path in paths:
        if subprocess.run(["git", "cat-file", "-e", f"HEAD:./{path.name}"], cwd=path.parent,
                          capture_output=True).returncode:
            return False
    return not subprocess.run(["git", "status", "--porcelain", "--", *map(str, paths)], cwd=CATALOG,
                              capture_output=True, text=True, check=True).stdout.strip()
