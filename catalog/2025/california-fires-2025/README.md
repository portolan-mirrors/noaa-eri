# 2025 California Fires: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/california-fires-2025/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after the 2025 California Fires to support emergency response.

This collection holds 256 tiles (293.1 GB) from 1 flight on
1 day from 2025-01-28 to 2025-01-28, within longitude -118.763 to -117.975
and latitude 34.012 to 34.225. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: California (United States of America) 248; off the 1:10m coastline 8.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20250128a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/california-fires-2025/20250128a-rgb/catalog.json) | 2025-01-28 | 256 | 293.1 GB | lzw | 256 | 7 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2025/california-fires-2025/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/california-fires-2025/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-117.9813, 34.1562))
ORDER BY datetime DESC;
```

```sql
-- claim check: 256 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/california-fires-2025/items.parquet')
HAVING count(*) <> 256 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2025_California_Fires/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/2025_eri/index.html>.
How this index is built: [provenance](../../README.md#provenance).
