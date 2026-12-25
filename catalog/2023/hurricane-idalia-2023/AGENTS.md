# Agent guide: Hurricane Idalia (2023)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-idalia-2023/items.parquet` (NOAA folder `s3://noaa-eri-pds/2023_Hurricane_Idalia/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20230831a_RGB`: 2023-08-31; bbox -83.713, 29.062, -82.900, 30.013
- `20230831b_RGB`: 2023-08-31; bbox -82.938, 27.575, -82.500, 29.100
- `20230901a_RGB`: 2023-09-01; bbox -82.875, 26.400, -81.950, 28.600
- `20230901b_RGB`: 2023-09-01; bbox -81.513, 30.700, -81.300, 31.238
- `20230902a_RGB`: 2023-09-02; bbox -83.625, 29.012, -82.637, 29.813

## Pixel CRS of the tiles

- EPSG:4326: 3,876 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-idalia-2023/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-82.9062, 29.2188))
ORDER BY datetime DESC LIMIT 1;
```
