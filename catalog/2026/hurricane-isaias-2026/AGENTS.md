# Agent guide: Hurricane Isaias (2026)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2026/hurricane-isaias-2026/items.parquet` (NOAA folder `s3://noaa-eri-pds/2026_Hurricane_Isaias/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20261010a_RGB`: 2026-10-10; bbox -85.363, 29.637, -85.262, 29.850
- `20261011a_RGB`: 2026-10-11; bbox -88.063, 29.975, -85.475, 30.488
- `20261011b_RGB`: 2026-10-11; bbox -87.388, 30.325, -86.800, 30.600
- `20261012a_RGB`: 2026-10-12; bbox -89.200, 30.112, -86.862, 30.813
- `20261012b_RGB`: 2026-10-12; bbox -89.663, 29.425, -88.062, 30.475
- `20261013a_RGB`: 2026-10-13; bbox -85.575, 29.625, -85.225, 30.050

## Pixel CRS of the tiles

- EPSG:4326: 5,599 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/hurricane-isaias-2026/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-85.2687, 29.7812))
ORDER BY datetime DESC LIMIT 1;
```
