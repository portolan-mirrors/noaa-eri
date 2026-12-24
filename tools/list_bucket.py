#!/usr/bin/env python3
"""List NOAA's ERI bucket anonymously into work/listing/objects.parquet.

One row per object: key, size, etag, last_modified. The bucket holds about
854,000 objects under about 53 event prefixes; the prefixes are listed in
parallel and the whole listing takes one to two minutes.

Run: .venv/bin/python tools/list_bucket.py
"""
from __future__ import annotations

import concurrent.futures as cf
import sys

import boto3
import pyarrow as pa
import pyarrow.parquet as pq
from botocore import UNSIGNED
from botocore.config import Config

from eri_common import BUCKET, BUCKET_REGION, LISTING

WORKERS = 16


def client():
    return boto3.client("s3", region_name=BUCKET_REGION,
                        config=Config(signature_version=UNSIGNED, max_pool_connections=WORKERS,
                                      retries={"max_attempts": 10, "mode": "standard"}))


def top_level(s3) -> tuple[list[str], list[tuple]]:
    """The top-level prefixes, and the objects at the bucket root."""
    prefixes, rows = [], []
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=BUCKET, Delimiter="/"):
        prefixes += [p["Prefix"] for p in page.get("CommonPrefixes", [])]
        rows += [row(o) for o in page.get("Contents", [])]
    return prefixes, rows


def row(o: dict) -> tuple:
    return (o["Key"], o["Size"], o["ETag"].strip('"'), o["LastModified"])


def list_prefix(s3, prefix: str) -> list[tuple]:
    rows = []
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=BUCKET, Prefix=prefix):
        rows += [row(o) for o in page.get("Contents", [])]
    return rows


def list_all(s3) -> list[tuple]:
    prefixes, rows = top_level(s3)
    if not prefixes:
        sys.exit("the bucket listing returned no prefixes")
    with cf.ThreadPoolExecutor(WORKERS) as ex:
        for part in ex.map(lambda p: list_prefix(s3, p), prefixes):
            rows += part
    rows.sort()
    return rows


def main() -> int:
    rows = list_all(client())
    table = pa.table({
        "key": pa.array([r[0] for r in rows], pa.string()),
        "size": pa.array([r[1] for r in rows], pa.int64()),
        "etag": pa.array([r[2] for r in rows], pa.string()),
        "last_modified": pa.array([r[3] for r in rows], pa.timestamp("us", tz="UTC")),
    })
    LISTING.parent.mkdir(parents=True, exist_ok=True)
    tmp = LISTING.with_suffix(".parquet.tmp")
    pq.write_table(table, tmp, compression="zstd")
    tmp.replace(LISTING)
    print(f"listed {len(rows):,} objects -> {LISTING}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
