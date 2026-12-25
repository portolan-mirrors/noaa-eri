# Agent guide: 2022 pre-event baseline imagery

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2022/pre-event-2022/items.parquet` (NOAA folder `s3://noaa-eri-pds/2022_Pre_Event/`).

## Flights (`"eri:flight"`) and their dates

- `CB2201a_OB_N_RGB`: 2022-01-01
- `EC2201a_OB_N_RGB`: 2022-01-01
- `GC2201a_OB_N_RGB`: 2022-01-01
- `GC2201b_OB_N_RGB`: 2022-01-01
- `WC2201a_OB_N_RGB`: 2022-01-01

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
