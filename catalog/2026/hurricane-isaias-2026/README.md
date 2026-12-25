# Hurricane Isaias (2026): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/hurricane-isaias-2026/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Isaias (2026) to support emergency response.

This collection holds 5,599 tiles (494.6 GB) from 6 flights on
4 days from 2026-10-10 to 2026-10-13, within longitude -89.663 to -85.225
and latitude 29.425 to 30.813. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Florida (United States of America) 1,983; Alabama (United States of America) 734; Mississippi (United States of America) 495; Louisiana (United States of America) 107; off the 1:10m coastline 2,280.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20261010a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/hurricane-isaias-2026/20261010a-rgb/catalog.json) | 2026-10-10 | 54 | 8.4 GB | lzw | 54 | 14 cm | EPSG:4326 |
| [20261011a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/hurricane-isaias-2026/20261011a-rgb/catalog.json) | 2026-10-11 | 1,621 | 160.7 GB | lzw | 1,621 | 23 cm | EPSG:4326 |
| [20261011b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/hurricane-isaias-2026/20261011b-rgb/catalog.json) | 2026-10-11 | 627 | 64.8 GB | lzw | 627 | 23 cm | EPSG:4326 |
| [20261012a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/hurricane-isaias-2026/20261012a-rgb/catalog.json) | 2026-10-12 | 1,745 | 143.8 GB | lzw | 1,745 | 23 cm | EPSG:4326 |
| [20261012b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/hurricane-isaias-2026/20261012b-rgb/catalog.json) | 2026-10-12 | 1,200 | 90.3 GB | lzw | 1,200 | 23 cm | EPSG:4326 |
| [20261013a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/hurricane-isaias-2026/20261013a-rgb/catalog.json) | 2026-10-13 | 352 | 26.6 GB | lzw | 352 | 23 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2026/hurricane-isaias-2026/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/hurricane-isaias-2026/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-85.2687, 29.7812))
ORDER BY datetime DESC;
```

```sql
-- claim check: 5,599 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/hurricane-isaias-2026/items.parquet')
HAVING count(*) <> 5599 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2026_Hurricane_Isaias/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/isaias_2026/index.html>.
How this index is built: [provenance](../../README.md#provenance).
