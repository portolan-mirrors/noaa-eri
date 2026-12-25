# Hurricane Erin (2025): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-erin-2025/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Erin (2025) to support emergency response.

This collection holds 1,125 tiles (313.9 GB) from 3 flights on
2 days from 2025-08-22 to 2025-08-23, within longitude -76.600 to -75.437
and latitude 34.525 to 36.988. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: North Carolina (United States of America) 552; Virginia (United States of America) 172; off the 1:10m coastline 401.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20250822a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-erin-2025/20250822a-rgb/catalog.json) | 2025-08-22 | 725 | 165.8 GB | lzw | 725 | 14 cm | EPSG:4326 |
| [20250823a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-erin-2025/20250823a-rgb/catalog.json) | 2025-08-23 | 44 | 17.1 GB | lzw | 44 | 9 cm | EPSG:4326 |
| [20250823b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-erin-2025/20250823b-rgb/catalog.json) | 2025-08-23 | 356 | 130.9 GB | lzw | 356 | 9 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-erin-2025/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-erin-2025/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-75.4437, 35.5687))
ORDER BY datetime DESC;
```

```sql
-- claim check: 1,125 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-erin-2025/items.parquet')
HAVING count(*) <> 1125 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2025_Hurricane_Erin/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/erin/index.html>.
How this index is built: [provenance](../../README.md#provenance).
