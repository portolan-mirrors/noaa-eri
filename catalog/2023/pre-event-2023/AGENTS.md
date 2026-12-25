# Agent guide: 2023 pre-event baseline imagery

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2023/pre-event-2023/items.parquet` (NOAA folder `s3://noaa-eri-pds/2023_Pre_Event/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `EC2301a_OB_N_RGB`: 2023-01-01; bbox -82.950, 24.500, -74.112, 39.738
- `GC2301a_OB_N_RGB`: 2023-01-01; bbox -97.500, 25.937, -88.787, 30.100
- `GC2301b_OB_N_RGB`: 2023-01-01; bbox -89.613, 25.087, -80.962, 30.738
- `MW2301a_ND_N_RGB`: 2023-01-01; bbox -91.175, 32.262, -89.962, 35.450
- `MW2301b_ND_N_RGB`: 2023-01-01; bbox -90.313, 37.112, -89.400, 38.563
- `WC2301a_OB_N_RGB`: 2023-01-01; bbox -124.775, 32.525, -117.075, 48.438

## Pixel CRS of the tiles

- EPSG:4326: 39,432 tiles

## Quirks of this event

- Every tile is dated January 1. That is NOAA's placeholder date for this baseline collection, not an acquisition date.

## Recipe: the tiles at a point

The dates are NOAA's January 1 placeholder, so they cannot pick the newest tile. List every candidate
and choose by flight (`eri:flight`) or by reading the pixels:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2023/pre-event-2023/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-74.1188, 39.6937))
ORDER BY "eri:flight", id;
```
