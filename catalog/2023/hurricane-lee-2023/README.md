# Hurricane Lee (2023): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-lee-2023/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Lee (2023) to support emergency response.

This collection holds 3,744 tiles (251.0 GB) from 2 flights on
1 day from 2023-09-17 to 2023-09-17, within longitude -69.163 to -66.912
and latitude 43.987 to 44.850. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America and Canada: Maine (United States of America) 1,804; New Brunswick (Canada) 1; off the 1:10m coastline 1,939.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20230917a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-lee-2023/20230917a-rgb/catalog.json) | 2023-09-17 | 1,463 | 97.7 GB | lzw | 1,463 | 26 cm | EPSG:4326 |
| [20230917b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-lee-2023/20230917b-rgb/catalog.json) | 2023-09-17 | 2,281 | 153.3 GB | lzw | 2,281 | 26 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-lee-2023/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-lee-2023/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-66.9188, 44.8063))
ORDER BY datetime DESC;
```

```sql
-- claim check: 3,744 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-lee-2023/items.parquet')
HAVING count(*) <> 3744 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2023_Hurricane_Lee/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/lee/index.html>.
How this index is built: [provenance](../../README.md#provenance).
