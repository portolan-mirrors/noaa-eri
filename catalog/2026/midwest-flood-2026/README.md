# 2026 Midwest Flood: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after the 2026 Midwest Flood to support emergency response.

This collection holds 5,520 tiles (462.5 GB) from 4 flights on
3 days from 2026-01-29 to 2026-02-01, within longitude -91.100 to -87.575
and latitude 33.312 to 35.463. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Tennessee (United States of America) 2,759; Mississippi (United States of America) 2,746; Alabama (United States of America) 15.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20260129a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/20260129a-rgb/catalog.json) | 2026-01-29 | 1,182 | 98.2 GB | lzw | 1,182 | 27 cm | EPSG:4326 |
| [20260129b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/20260129b-rgb/catalog.json) | 2026-01-29 | 509 | 40.5 GB | lzw | 509 | 27 cm | EPSG:4326 |
| [20260130a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/20260130a-rgb/catalog.json) | 2026-01-30 | 1,944 | 164.7 GB | lzw | 1,944 | 27 cm | EPSG:4326 |
| [20260201a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/20260201a-rgb/catalog.json) | 2026-02-01 | 1,885 | 159.1 GB | lzw | 1,885 | 27 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-87.6063, 35.2687))
ORDER BY datetime DESC;
```

```sql
-- claim check: 5,520 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/items.parquet')
HAVING count(*) <> 5520 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2026_Midwest_Flood/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/2026_eri/index.html>.
How this index is built: [provenance](../../README.md#provenance).
