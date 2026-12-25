# Agent guide: Hurricane Lee (2023)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-lee-2023/items.parquet` (NOAA folder `s3://noaa-eri-pds/2023_Hurricane_Lee/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20230917a_RGB`: 2023-09-17; bbox -68.525, 44.062, -66.912, 44.850
- `20230917b_RGB`: 2023-09-17; bbox -69.163, 43.987, -67.475, 44.675

## Pixel CRS of the tiles

- EPSG:4326: 3,744 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-lee-2023/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-66.9188, 44.8063))
ORDER BY datetime DESC LIMIT 1;
```
