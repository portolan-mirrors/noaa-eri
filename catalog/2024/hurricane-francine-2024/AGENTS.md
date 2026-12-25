# Agent guide: Hurricane Francine (2024)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-francine-2024/items.parquet` (NOAA folder `s3://noaa-eri-pds/2024_Hurricane_Francine/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20240913a_RGB`: 2024-09-13; bbox -90.688, 29.062, -89.937, 29.275
- `20240916a_RGB`: 2024-09-16; bbox -91.625, 29.337, -90.612, 29.800
- `20240917a_RGB`: 2024-09-17; bbox -91.088, 29.450, -90.725, 29.650
- `20240917b_RGB`: 2024-09-17; bbox -90.875, 29.200, -90.637, 29.575

## Pixel CRS of the tiles

- EPSG:4326: 869 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-francine-2024/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-89.9437, 29.2563))
ORDER BY datetime DESC LIMIT 1;
```
