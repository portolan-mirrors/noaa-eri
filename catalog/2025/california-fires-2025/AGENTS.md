# Agent guide: 2025 California Fires

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2025/california-fires-2025/items.parquet` (NOAA folder `s3://noaa-eri-pds/2025_California_Fires/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20250128a_RGB`: 2025-01-28; bbox -118.763, 34.012, -117.975, 34.225

## Pixel CRS of the tiles

- EPSG:4326: 256 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/california-fires-2025/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-117.9813, 34.1562))
ORDER BY datetime DESC LIMIT 1;
```
