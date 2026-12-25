# Hurricane Ida (2021): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Ida (2021) to support emergency response.

This collection holds 3,953 tiles (703.2 GB) from 8 flights on
4 days from 2021-08-30 to 2021-09-02, within longitude -93.400 to -88.612
and latitude 29.012 to 30.500. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Louisiana (United States of America) 3,001; Mississippi (United States of America) 377; off the 1:10m coastline 575.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20210830a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/20210830a-rgb/catalog.json) | 2021-08-30 | 890 | 135.4 GB | lzw | 890 | 14 cm | EPSG:4326 |
| [20210830b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/20210830b-rgb/catalog.json) | 2021-08-30 | 220 | 22.1 GB | lzw | 220 | 14 cm | EPSG:4326 |
| [20210831a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/20210831a-rgb/catalog.json) | 2021-08-31 | 1,295 | 182.8 GB | lzw | 1,295 | 14 cm | EPSG:4326 |
| [20210831b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/20210831b-rgb/catalog.json) | 2021-08-31 | 140 | 18.5 GB | lzw | 140 | 14 cm | EPSG:4326 |
| [20210901a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/20210901a-rgb/catalog.json) | 2021-09-01 | 640 | 156.5 GB | lzw | 640 | 9 cm | EPSG:4326 |
| [20210901b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/20210901b-rgb/catalog.json) | 2021-09-01 | 289 | 56.2 GB | lzw | 289 | 9 cm | EPSG:4326 |
| [20210902a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/20210902a-rgb/catalog.json) | 2021-09-02 | 347 | 64.1 GB | lzw | 347 | 14 cm | EPSG:4326 |
| [20210902b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/20210902b-rgb/catalog.json) | 2021-09-02 | 132 | 67.4 GB | lzw | 132 | 9 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-89.9813, 29.8563))
ORDER BY datetime DESC;
```

```sql
-- claim check: 3,953 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/items.parquet')
HAVING count(*) <> 3953 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2021_Hurricane_Ida/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/ida/index.html>.
How this index is built: [provenance](../../README.md#provenance).
