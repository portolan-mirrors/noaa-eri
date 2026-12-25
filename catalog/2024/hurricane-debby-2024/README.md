# Hurricane Debby (2024): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-debby-2024/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Debby (2024) to support emergency response.

This collection holds 1,753 tiles (426.5 GB) from 3 flights on
3 days from 2024-08-07 to 2024-08-12, within longitude -83.725 to -82.500
and latitude 28.500 to 30.425. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Florida (United States of America) 1,354; off the 1:10m coastline 399.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20240807a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-debby-2024/20240807a-rgb/catalog.json) | 2024-08-07 | 612 | 132.7 GB | lzw | 612 | 14 cm | EPSG:4326 |
| [20240808a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-debby-2024/20240808a-rgb/catalog.json) | 2024-08-08 | 804 | 195.5 GB | lzw | 804 | 14 cm | EPSG:4326 |
| [20240812a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-debby-2024/20240812a-rgb/catalog.json) | 2024-08-12 | 337 | 98.3 GB | lzw | 337 | 14 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-debby-2024/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-debby-2024/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-82.5438, 28.8438))
ORDER BY datetime DESC;
```

```sql
-- claim check: 1,753 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-debby-2024/items.parquet')
HAVING count(*) <> 1753 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2024_Hurricane_Debby/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/debby/index.html>.
How this index is built: [provenance](../../README.md#provenance).
