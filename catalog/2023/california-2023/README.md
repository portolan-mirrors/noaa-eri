# 2023 California: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey filed under the bucket folder `2023_California/`.

This collection holds 15,012 tiles (864.1 GB) from 10 flights on
8 days from 2023-01-23 to 2023-02-06, within longitude -124.775 to -117.075
and latitude 32.525 to 48.438. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America and Mexico: California (United States of America) 7,204; Oregon (United States of America) 1,301; Washington (United States of America) 1,190; Baja California (Mexico) 4; off the 1:10m coastline 5,313.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20230123a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230123a-rgb/catalog.json) | 2023-01-23 | 1,213 | 89.4 GB | lzw | 1,213 | 27 cm | EPSG:4326 |
| [20230124a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230124a-rgb/catalog.json) | 2023-01-24 | 678 | 54.0 GB | lzw | 678 | 27 cm | EPSG:4326 |
| [20230124b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230124b-rgb/catalog.json) | 2023-01-24 | 1,386 | 74.9 GB | lzw | 1,386 | 27 cm | EPSG:4326 |
| [20230125a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230125a-rgb/catalog.json) | 2023-01-25 | 727 | 44.0 GB | lzw | 727 | 27 cm | EPSG:4326 |
| [20230125b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230125b-rgb/catalog.json) | 2023-01-25 | 680 | 38.9 GB | lzw | 680 | 27 cm | EPSG:4326 |
| [20230126a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230126a-rgb/catalog.json) | 2023-01-26 | 2,150 | 110.1 GB | lzw | 2,150 | 26 cm | EPSG:4326 |
| [20230127a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230127a-rgb/catalog.json) | 2023-01-27 | 2,172 | 119.0 GB | lzw | 2,172 | 27 cm | EPSG:4326 |
| [20230129a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230129a-rgb/catalog.json) | 2023-01-29 | 3,535 | 190.8 GB | lzw | 3,535 | 25 cm | EPSG:4326 |
| [20230204a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230204a-rgb/catalog.json) | 2023-02-04 | 2,021 | 117.9 GB | lzw | 2,021 | 27 cm | EPSG:4326 |
| [20230206a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230206a-rgb/catalog.json) | 2023-02-06 | 450 | 25.1 GB | lzw | 450 | 28 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-122.4688, 38.4313))
ORDER BY datetime DESC;
```

```sql
-- claim check: 15,012 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/items.parquet')
HAVING count(*) <> 15012 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations


- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2023_California/`. NOAA's viewer index: <https://storms.ngs.noaa.gov/>.
How this index is built: [provenance](../../README.md#provenance).
