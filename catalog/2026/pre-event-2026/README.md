# 2026 pre-event baseline imagery: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey filed under the bucket folder `2026_Pre_Event/`, which belongs to no single event. NOAA's tutorial for the bucket is titled "Using Emergency Response and Pre-Event Imagery" ([PDF](https://github.com/NOAA-Big-Data-Program/bdp-data-docs/blob/main/NGS/NOAA_ER_Pre_Event_Data.pdf)) but does not describe the folder.

This collection holds 39,151 tiles (1.92 TB) from 7 flights on
1 day from 2026-01-01 to 2026-01-01, within longitude -124.775 to -73.262
and latitude 24.500 to 48.438. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America and Mexico: Florida (United States of America) 5,892; California (United States of America) 5,131; Texas (United States of America) 2,132; Louisiana (United States of America) 2,072; Oregon (United States of America) 1,319; North Carolina (United States of America) 1,245; Washington (United States of America) 1,220; South Carolina (United States of America) 970; New Jersey (United States of America) 657; Alabama (United States of America) 576; Virginia (United States of America) 495; Georgia (United States of America) 447; 6 more divisions 848; off the 1:10m coastline 16,147.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [EC2601a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/ec2601a-ob-n-rgb/catalog.json) | 2026-01-01 | 8,890 | 438.2 GB | deflate | 8,890 | 28 cm | EPSG:4326 |
| [EC2601b_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/ec2601b-ob-n-rgb/catalog.json) | 2026-01-01 | 2,374 | 101.7 GB | deflate | 2,374 | 27 cm | EPSG:4326 |
| [GC2601a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/gc2601a-ob-n-rgb/catalog.json) | 2026-01-01 | 3,214 | 149.5 GB | deflate | 3,214 | 28 cm | EPSG:4326 |
| [GC2601b_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/gc2601b-ob-n-rgb/catalog.json) | 2026-01-01 | 2,029 | 90.0 GB | deflate | 2,029 | 28 cm | EPSG:4326 |
| [GC2601c_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/gc2601c-ob-n-rgb/catalog.json) | 2026-01-01 | 9,548 | 474.9 GB | deflate | 9,548 | 28 cm | EPSG:4326 |
| [WC2601a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/wc2601a-ob-n-rgb/catalog.json) | 2026-01-01 | 9,349 | 471.4 GB | deflate | 9,349 | 27 cm | EPSG:4326 |
| [WC2601b_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/wc2601b-ob-n-rgb/catalog.json) | 2026-01-01 | 3,747 | 191.1 GB | deflate | 3,747 | 25 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, with their URLs. Every tile carries the same placeholder date, so this lists candidates by flight and does not say which is newest:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-75.4188, 35.6562))
ORDER BY "eri:flight", id;
```

```sql
-- claim check: 39,151 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/items.parquet')
HAVING count(*) <> 39151 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- Every tile is dated January 1. That is NOAA's placeholder date for this baseline collection, not an acquisition date.
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2026_Pre_Event/`. NOAA's viewer index: <https://storms.ngs.noaa.gov/>.
How this index is built: [provenance](../../README.md#provenance).
