# Agent guide: 2026 pre-event baseline imagery

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/items.parquet` (NOAA folder `s3://noaa-eri-pds/2026_Pre_Event/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `EC2601a_OB_N_RGB`: 2026-01-01; bbox -82.950, 24.500, -75.412, 37.175
- `EC2601b_OB_N_RGB`: 2026-01-01; bbox -75.925, 37.075, -73.262, 40.650
- `GC2601a_OB_N_RGB`: 2026-01-01; bbox -97.500, 25.937, -94.675, 29.400
- `GC2601b_OB_N_RGB`: 2026-01-01; bbox -94.225, 29.000, -89.825, 29.838
- `GC2601c_OB_N_RGB`: 2026-01-01; bbox -94.825, 24.600, -80.762, 30.738
- `WC2601a_OB_N_RGB`: 2026-01-01; bbox -124.625, 32.525, -117.075, 43.750
- `WC2601b_OB_N_RGB`: 2026-01-01; bbox -124.775, 32.762, -118.325, 48.438

## Pixel CRS of the tiles

- EPSG:4326: 39,151 tiles

## Quirks of this event

- Every tile is dated January 1. That is NOAA's placeholder date for this baseline collection, not an acquisition date.

## Recipe: the tiles at a point

The dates are NOAA's January 1 placeholder, so they cannot pick the newest tile. List every candidate
and choose by flight (`eri:flight`) or by reading the pixels:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-75.4188, 35.6562))
ORDER BY "eri:flight", id;
```
