# Hurricane Francine (2024): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-francine-2024/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Francine (2024) to support emergency response.

This collection holds 869 tiles (232.2 GB) from 4 flights on
3 days from 2024-09-13 to 2024-09-17, within longitude -91.625 to -89.937
and latitude 29.062 to 29.800. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Louisiana (United States of America) 789; off the 1:10m coastline 80.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20240913a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-francine-2024/20240913a-rgb/catalog.json) | 2024-09-13 | 150 | 105.2 GB | lzw | 150 | 7 cm | EPSG:4326 |
| [20240916a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-francine-2024/20240916a-rgb/catalog.json) | 2024-09-16 | 473 | 88.7 GB | lzw | 473 | 14 cm | EPSG:4326 |
| [20240917a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-francine-2024/20240917a-rgb/catalog.json) | 2024-09-17 | 97 | 15.2 GB | lzw | 97 | 14 cm | EPSG:4326 |
| [20240917b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-francine-2024/20240917b-rgb/catalog.json) | 2024-09-17 | 149 | 23.1 GB | lzw | 149 | 14 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-francine-2024/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-francine-2024/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-89.9437, 29.2563))
ORDER BY datetime DESC;
```

```sql
-- claim check: 869 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-francine-2024/items.parquet')
HAVING count(*) <> 869 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2024_Hurricane_Francine/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/francine/index.html>.
How this index is built: [provenance](../../README.md#provenance).
