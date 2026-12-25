# Agent guide: 2022 pre-event baseline imagery

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2022/pre-event-2022/items.parquet` (NOAA folder `s3://noaa-eri-pds/2022_Pre_Event/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `CB2201a_OB_N_RGB`: 2022-01-01; bbox -67.513, 17.662, -64.550, 18.525
- `EC2201a_OB_N_RGB`: 2022-01-01; bbox -81.825, 24.537, -69.900, 43.688
- `GC2201a_OB_N_RGB`: 2022-01-01; bbox -97.450, 25.087, -80.912, 30.425
- `GC2201b_OB_N_RGB`: 2022-01-01; bbox -95.125, 28.887, -89.025, 29.500
- `WC2201a_OB_N_RGB`: 2022-01-01; bbox -124.763, 32.675, -117.225, 48.413

## Pixel CRS of the tiles

- EPSG:4326: 24,566 tiles

## Quirks of this event

- Every tile is dated January 1. That is NOAA's placeholder date for this baseline collection, not an acquisition date.

## Recipe: the tiles at a point

The dates are NOAA's January 1 placeholder, so they cannot pick the newest tile. List every candidate
and choose by flight (`eri:flight`) or by reading the pixels:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2022/pre-event-2022/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-64.5563, 17.7437))
ORDER BY "eri:flight", id;
```
