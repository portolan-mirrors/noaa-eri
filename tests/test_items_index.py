#!/usr/bin/env python3
"""Every collection has an items.parquet the tree agrees with.

For each catalog/<year>/<event>/collection.json:

- an `items` asset with role collection-mirror, href ./items.parquet and the
  parquet media type;
- the file exists (assemble.py writes it; in CI, `assemble.py
  --from-published` downloads it), is stac-geoparquet with the columns a
  reader needs (id, stac_version, assets, bbox, geometry, datetime), holds
  table:row_count rows and as many distinct ids;
- one item JSON on disk per row.

Fails when a collection has no index, so a new event can never be published
without one.

Run: .venv/bin/python tests/test_items_index.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
REQUIRED = {"id", "stac_version", "assets", "bbox", "geometry", "datetime", "collection"}

errors: list[str] = []
collections = sorted(CATALOG.glob("[0-9][0-9][0-9][0-9]/*/collection.json"))
if not collections:
    errors.append("no collections under catalog/<year>/")
for path in collections:
    rel = path.relative_to(ROOT)
    doc = json.loads(path.read_text())
    asset = doc.get("assets", {}).get("items")
    if not asset:
        errors.append(f"{rel}: no items asset")
        continue
    if asset.get("href") != "./items.parquet" or "collection-mirror" not in asset.get("roles", []) \
            or asset.get("type") != "application/vnd.apache.parquet":
        errors.append(f"{rel}: the items asset is not ./items.parquet with role collection-mirror")
    parquet = path.parent / "items.parquet"
    if not parquet.exists():
        errors.append(f"{rel}: items.parquet is missing")
        continue
    table = pq.read_table(parquet, columns=None)
    missing = REQUIRED - set(table.column_names)
    if missing:
        errors.append(f"{rel}: items.parquet lacks {sorted(missing)}")
        continue
    meta = pq.read_metadata(parquet).metadata or {}
    if b"geo" not in meta:
        errors.append(f"{rel}: items.parquet has no GeoParquet 'geo' metadata")
    ids = table.column("id").to_pylist()
    if len(ids) != asset.get("table:row_count"):
        errors.append(f"{rel}: {len(ids)} rows, table:row_count says {asset.get('table:row_count')}")
    if len(set(ids)) != len(ids):
        errors.append(f"{rel}: duplicate ids in items.parquet")
    if set(table.column("collection").to_pylist()) != {doc["id"]}:
        errors.append(f"{rel}: items.parquet rows name another collection")
    on_disk = sum(1 for _ in path.parent.glob("*/*/*/*.json"))
    if on_disk != len(ids):
        errors.append(f"{rel}: {on_disk} item JSON files on disk, {len(ids)} rows in items.parquet")

for e in errors:
    print(f"error  {e}")
if errors:
    sys.exit(1)
print(f"OK: {len(collections)} collections, each with a matching items.parquet")
