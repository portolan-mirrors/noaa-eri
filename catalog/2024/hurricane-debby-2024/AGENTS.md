# Agent guide: Hurricane Debby (2024)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-debby-2024/items.parquet` (NOAA folder `s3://noaa-eri-pds/2024_Hurricane_Debby/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20240807a_RGB`: 2024-08-07; bbox -83.288, 28.800, -82.537, 29.475
- `20240808a_RGB`: 2024-08-08; bbox -83.725, 29.362, -82.550, 30.425
- `20240812a_RGB`: 2024-08-12; bbox -82.650, 28.500, -82.500, 28.900

## Pixel CRS of the tiles

- EPSG:4326: 1,753 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-debby-2024/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-82.5438, 28.8438))
ORDER BY datetime DESC LIMIT 1;
```
