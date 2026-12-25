#!/usr/bin/env python3
"""Where an event's tiles are: a count per first-level division.

Each tile goes to the Natural Earth 1:10m admin-1 division (state,
province, parish, island district) its footprint overlaps most; a tile that
overlaps none (water, or shore beyond the 1:10m outline) is "off the 1:10m coastline". Natural Earth is public domain. The zip is
downloaded once into work/upstream/ne/ and checked against a pinned sha256,
so every build counts against the same boundaries. It comes from the copy
in this mirror's bucket (vendor/, outside the catalog, named by its sha256,
never replaced), else from Natural Earth; each source is retried, and
tools/sync.py fetches it before any other work.

Run: .venv/bin/python tools/places.py <items.parquet>   (prints the counts)
"""
from __future__ import annotations

import hashlib
import sys
import time
import urllib.request
from pathlib import Path

import duckdb

from eri_common import WORK

NE_SHA256 = "efc59726337323058f9446210adc96673179cd344e053666ee3d28cb58ba2b05"
NE_URLS = [
    f"https://data.source.coop/portolan-mirrors/noaa-eri/vendor/ne_10m_admin_1_states_provinces-{NE_SHA256[:8]}.zip",
    "https://naciscdn.org/naturalearth/10m/cultural/ne_10m_admin_1_states_provinces.zip",
]
NE_ZIP = WORK / "upstream" / "ne" / "ne_10m_admin_1_states_provinces.zip"
NE_CITATION = ("[Natural Earth](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/) 1:10m admin-1 "
               "boundaries, public domain")
OVER_WATER = "off the 1:10m coastline"

_con: duckdb.DuckDBPyConnection | None = None


def ne_zip() -> Path:
    """The Natural Earth zip with the pinned sha256, downloaded if missing.
    Tries each source in NE_URLS three times; a download with another sha256
    is discarded. Exits when no source gives the pinned file."""
    if NE_ZIP.exists() and hashlib.sha256(NE_ZIP.read_bytes()).hexdigest() == NE_SHA256:
        return NE_ZIP
    NE_ZIP.parent.mkdir(parents=True, exist_ok=True)
    part = NE_ZIP.with_suffix(".part")
    problems = []
    for url in NE_URLS:
        for attempt in range(3):
            try:
                with urllib.request.urlopen(url, timeout=300) as resp, part.open("wb") as out:
                    while chunk := resp.read(1 << 20):
                        out.write(chunk)
            except OSError as exc:  # URLError, HTTPError and socket errors
                problems.append(f"{url}: {exc}")
                time.sleep(5 * (attempt + 1))
                continue
            digest = hashlib.sha256(part.read_bytes()).hexdigest()
            if digest == NE_SHA256:
                part.replace(NE_ZIP)
                return NE_ZIP
            problems.append(f"{url}: sha256 {digest}, not the pinned {NE_SHA256}")
            break  # a different file will not change on retry
    part.unlink(missing_ok=True)
    sys.exit("no source gave the pinned Natural Earth admin-1 zip:\n  " + "\n  ".join(problems))


def connection() -> duckdb.DuckDBPyConnection:
    """One connection with the admin-1 polygons loaded (table admin1)."""
    global _con
    if _con is None:
        con = duckdb.connect()
        con.sql("INSTALL spatial; LOAD spatial;")
        # WKB round trip: drop the CRS tags, both sides are WGS 84 longitude/latitude.
        con.sql(f"""CREATE TABLE admin1 AS
            SELECT name, admin, ST_GeomFromWKB(ST_AsWKB(geom)) AS geom
            FROM ST_Read('/vsizip/{ne_zip()}/ne_10m_admin_1_states_provinces.shp')""")
        _con = con
    return _con


def places(parquet: Path) -> list[tuple[str, str, int]]:
    """(division, country, tiles) for one items.parquet, most tiles first;
    tiles over no division count under (OVER_WATER, "", n)."""
    con = connection()
    rows = con.execute("""
        WITH t AS (SELECT id, ST_GeomFromWKB(ST_AsWKB(geometry)) AS g FROM read_parquet(?)),
        hit AS (
            SELECT t.id, a.name, a.admin,
                   row_number() OVER (PARTITION BY t.id ORDER BY ST_Area(ST_Intersection(t.g, a.geom)) DESC,
                                      a.admin, a.name) AS k
            FROM t JOIN admin1 a ON ST_Intersects(t.g, a.geom))
        SELECT coalesce(h.name, ?) AS division, coalesce(h.admin, '') AS country, count(*) AS n
        FROM t LEFT JOIN hit h ON h.id = t.id AND h.k = 1
        GROUP BY 1, 2 ORDER BY n DESC, country, division""", [str(parquet), OVER_WATER]).fetchall()
    return [(d, c, int(n)) for d, c, n in rows]


def countries(rows: list[tuple[str, str, int]]) -> list[str]:
    """The countries in places() output, most tiles first."""
    total: dict[str, int] = {}
    for _, c, n in rows:
        if c:
            total[c] = total.get(c, 0) + n
    return sorted(total, key=lambda c: (-total[c], c))


if __name__ == "__main__":
    for row in places(Path(sys.argv[1])):
        print(*row, sep="\t")
