# Agent guide: 2024 pre-event baseline imagery

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2024/pre-event-2024/items.parquet` (NOAA folder `s3://noaa-eri-pds/2024_Pre_Event/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `CB2401a_OB_N_RGB`: 2024-03-19; bbox -67.513, 17.662, -64.700, 18.550
- `EC2401a_OB_N_RGB`: 2024-04-14; bbox -82.950, 24.500, -74.262, 39.488

## Pixel CRS of the tiles

- EPSG:4326: 10,844 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/pre-event-2024/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-64.7062, 17.6812))
ORDER BY datetime DESC LIMIT 1;
```
