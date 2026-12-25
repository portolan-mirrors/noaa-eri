# Agent guide: 2025 pre-event baseline imagery

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2025/pre-event-2025/items.parquet` (NOAA folder `s3://noaa-eri-pds/2025_Pre_Event/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `EC2501a_OB_N_RGB`: 2025-01-01; bbox -82.950, 24.500, -80.025, 32.075
- `GC2501a_OB_N_RGB`: 2025-01-01; bbox -97.500, 25.087, -80.950, 30.738

## Pixel CRS of the tiles

- EPSG:4326: 18,737 tiles

## Quirks of this event

- Every tile is dated January 1. That is NOAA's placeholder date for this baseline collection, not an acquisition date.

## Recipe: the tiles at a point

The dates are NOAA's January 1 placeholder, so they cannot pick the newest tile. List every candidate
and choose by flight (`eri:flight`) or by reading the pixels:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/pre-event-2025/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-80.0312, 26.5312))
ORDER BY "eri:flight", id;
```
