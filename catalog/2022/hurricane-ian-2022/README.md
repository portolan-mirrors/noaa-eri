# Hurricane Ian (2022): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Ian (2022) to support emergency response.

This collection holds 13,737 tiles (1.16 TB) from 13 flights on
5 days from 2022-09-29 to 2022-10-03, within longitude -83.013 to -78.462
and latitude 24.500 to 33.963. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Florida (United States of America) 7,080; South Carolina (United States of America) 2,301; North Carolina (United States of America) 54; Georgia (United States of America) 23; off the 1:10m coastline 4,279.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20220929a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20220929a-rgb/catalog.json) | 2022-09-29 | 452 | 21.9 GB | lzw | 452 | 28 cm | EPSG:4326 |
| [20220930a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20220930a-rgb/catalog.json) | 2022-09-30 | 485 | 36.0 GB | lzw | 485 | 24 cm | EPSG:4326 |
| [20220930b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20220930b-rgb/catalog.json) | 2022-09-30 | 1,818 | 173.0 GB | lzw | 1,818 | 24 cm | EPSG:4326 |
| [20220930c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20220930c-rgb/catalog.json) | 2022-09-30 | 726 | 56.7 GB | lzw | 726 | 24 cm | EPSG:4326 |
| [20220930d_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20220930d-rgb/catalog.json) | 2022-09-30 | 1,818 | 173.2 GB | lzw | 1,818 | 24 cm | EPSG:4326 |
| [20221001a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20221001a-rgb/catalog.json) | 2022-10-01 | 1,718 | 129.2 GB | lzw | 1,718 | 24 cm | EPSG:4326 |
| [20221001b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20221001b-rgb/catalog.json) | 2022-10-01 | 1,045 | 78.2 GB | lzw | 1,045 | 23 cm | EPSG:4326 |
| [20221001c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20221001c-rgb/catalog.json) | 2022-10-01 | 995 | 88.8 GB | lzw | 995 | 23 cm | EPSG:4326 |
| [20221002a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20221002a-rgb/catalog.json) | 2022-10-02 | 1,222 | 128.1 GB | lzw | 1,222 | 23 cm | EPSG:4326 |
| [20221002b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20221002b-rgb/catalog.json) | 2022-10-02 | 1,485 | 134.5 GB | lzw | 1,485 | 23 cm | EPSG:4326 |
| [20221002c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20221002c-rgb/catalog.json) | 2022-10-02 | 972 | 60.5 GB | lzw | 972 | 23 cm | EPSG:4326 |
| [20221002d_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20221002d-rgb/catalog.json) | 2022-10-02 | 832 | 68.3 GB | lzw | 832 | 23 cm | EPSG:4326 |
| [20221003a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20221003a-rgb/catalog.json) | 2022-10-03 | 169 | 12.7 GB | lzw | 169 | 23 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-81.7938, 26.6812))
ORDER BY datetime DESC;
```

```sql
-- claim check: 13,737 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/items.parquet')
HAVING count(*) <> 13737 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2022_Hurricane_Ian/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/ian/index.html>.
How this index is built: [provenance](../../README.md#provenance).
