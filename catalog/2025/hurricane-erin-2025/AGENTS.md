# Agent guide: Hurricane Erin (2025)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-erin-2025/items.parquet` (NOAA folder `s3://noaa-eri-pds/2025_Hurricane_Erin/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20250822a_RGB`: 2025-08-22; bbox -76.338, 35.200, -75.437, 36.988
- `20250823a_RGB`: 2025-08-23; bbox -75.813, 35.137, -75.700, 35.263
- `20250823b_RGB`: 2025-08-23; bbox -76.600, 34.525, -75.500, 35.263

## Pixel CRS of the tiles

- EPSG:4326: 1,125 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-erin-2025/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-75.4437, 35.5687))
ORDER BY datetime DESC LIMIT 1;
```
