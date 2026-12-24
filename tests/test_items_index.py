#!/usr/bin/env python3
"""Every collection has an items.parquet the tree agrees with.

For each catalog/<year>/<event>/collection.json:

- an `items` asset with role collection-mirror, href ./items.parquet and the
  parquet media type;
- the file exists (assemble.py writes it; in CI, `assemble.py
  --from-published` downloads it), is stac-geoparquet with the columns a
  reader needs (id, stac_version, assets, bbox, geometry, datetime), holds
  table:row_count rows and as many distinct ids;
- the item JSON files on disk are exactly the rows, id for id.

Fails when a collection has no index, so a new event can never be published
without one.

Run: .venv/bin/python tests/test_items_index.py
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
REQUIRED = {"id", "stac_version", "assets", "bbox", "geometry", "datetime", "collection"}

def check(path: Path, base: Path) -> list[str]:
    """The problems with one collection.json and its items.parquet."""
    errors: list[str] = []
    rel = path.relative_to(base)
    doc = json.loads(path.read_text())
    asset = doc.get("assets", {}).get("items")
    if not asset:
        return [f"{rel}: no items asset"]
    if asset.get("href") != "./items.parquet" or "collection-mirror" not in asset.get("roles", []) \
            or asset.get("type") != "application/vnd.apache.parquet":
        errors.append(f"{rel}: the items asset is not ./items.parquet with role collection-mirror")
    parquet = path.parent / "items.parquet"
    if not parquet.exists():
        return errors + [f"{rel}: items.parquet is missing"]
    table = pq.read_table(parquet)
    missing = REQUIRED - set(table.column_names)
    if missing:
        return errors + [f"{rel}: items.parquet lacks {sorted(missing)}"]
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
    on_disk = []
    for item_path in path.parent.glob("*/*/*/*.json"):
        item_id = json.loads(item_path.read_text()).get("id")
        if item_id != item_path.stem:
            errors.append(f"{item_path.relative_to(base)}: id {item_id!r} does not match its file name")
        on_disk.append(item_id)
    missing_json = set(ids) - set(on_disk)
    extra_json = set(on_disk) - set(ids)
    if len(on_disk) != len(set(on_disk)):
        errors.append(f"{rel}: an item id appears twice in the tree")
    if missing_json or extra_json:
        errors.append(f"{rel}: {len(missing_json)} rows without item JSON (e.g. {sorted(missing_json)[:2]}), "
                      f"{len(extra_json)} item JSON files without a row (e.g. {sorted(extra_json)[:2]})")
    return errors


def self_test() -> None:
    """A tree with items a and b and an index with rows a and c must fail."""
    import pyarrow as pa

    with tempfile.TemporaryDirectory() as tmp:
        coll = Path(tmp) / "2000" / "x-2000"
        for iid in ("a", "b"):
            (coll / "f" / "c" / iid).mkdir(parents=True)
            (coll / "f" / "c" / iid / f"{iid}.json").write_text(json.dumps({"id": iid}))
        table = pa.table({"id": ["a", "c"], "stac_version": ["1.1.0"] * 2, "assets": [{"k": 1}] * 2,
                          "bbox": [[0.0]] * 2, "geometry": [b""] * 2, "datetime": ["2000"] * 2,
                          "collection": ["x-2000"] * 2})
        table = table.replace_schema_metadata({"geo": "{}"})
        pq.write_table(table, coll / "items.parquet")
        (coll / "collection.json").write_text(json.dumps({"id": "x-2000", "assets": {"items": {
            "href": "./items.parquet", "roles": ["collection-mirror"], "type": "application/vnd.apache.parquet",
            "table:row_count": 2}}}))
        found = check(coll / "collection.json", Path(tmp))
        if not any("without item JSON" in e for e in found):
            sys.exit(f"self-test: a same-count substitution passed the check ({found})")
        # Same file names, but b.json holds item c: also a failure.
        (coll / "f" / "c" / "b" / "b.json").write_text(json.dumps({"id": "c"}))
        table = table.set_column(0, "id", pa.array(["a", "b"]))
        pq.write_table(table.replace_schema_metadata({"geo": "{}"}), coll / "items.parquet")
        found = check(coll / "collection.json", Path(tmp))
        if not any("does not match its file name" in e for e in found):
            sys.exit(f"self-test: an item JSON holding another id passed the check ({found})")


self_test()
errors: list[str] = []
collections = sorted(CATALOG.glob("[0-9][0-9][0-9][0-9]/*/collection.json"))
if not collections:
    errors.append("no collections under catalog/<year>/")
for path in collections:
    errors += check(path, ROOT)

for e in errors:
    print(f"error  {e}")
if errors:
    sys.exit(1)
print(f"OK: {len(collections)} collections, each with a matching items.parquet")
