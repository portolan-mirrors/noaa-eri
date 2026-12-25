# 2025 Midwest Flood: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after the 2025 Midwest Flood to support emergency response.

This collection holds 4,083 tiles (697.0 GB) from 6 flights on
3 days from 2025-04-10 to 2025-04-13, within longitude -87.650 to -84.525
and latitude 36.600 to 38.388. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Kentucky (United States of America) 3,952; Indiana (United States of America) 87; Tennessee (United States of America) 44.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20250410a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/20250410a-rgb/catalog.json) | 2025-04-10 | 267 | 73.9 GB | lzw | 267 | 14 cm | EPSG:4326 |
| [20250412a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/20250412a-rgb/catalog.json) | 2025-04-12 | 1,528 | 174.9 GB | lzw | 1,528 | 22 cm | EPSG:4326 |
| [20250412b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/20250412b-rgb/catalog.json) | 2025-04-12 | 239 | 73.9 GB | lzw | 239 | 13 cm | EPSG:4326 |
| [20250412c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/20250412c-rgb/catalog.json) | 2025-04-12 | 736 | 231.0 GB | lzw | 736 | 13 cm | EPSG:4326 |
| [20250412d_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/20250412d-rgb/catalog.json) | 2025-04-12 | 584 | 63.6 GB | lzw | 584 | 22 cm | EPSG:4326 |
| [20250413a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/20250413a-rgb/catalog.json) | 2025-04-13 | 729 | 79.6 GB | lzw | 729 | 22 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-85.6937, 37.0187))
ORDER BY datetime DESC;
```

```sql
-- claim check: 4,083 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/items.parquet')
HAVING count(*) <> 4083 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2025_Midwest_Flood/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/2025_eri/index.html>.
How this index is built: [provenance](../../README.md#provenance).
