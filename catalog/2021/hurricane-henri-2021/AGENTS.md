# Agent guide: Hurricane Henri (2021)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-henri-2021/items.parquet` (NOAA folder `s3://noaa-eri-pds/2021_Hurricane_Henri/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20210823a_RGB`: 2021-08-23; bbox -72.138, 40.912, -69.912, 41.438
- `20210823b_RGB`: 2021-08-23; bbox -71.575, 41.175, -71.550, 41.238
- `20210824a_RGB`: 2021-08-24; bbox -72.175, 41.212, -69.925, 41.675
- `20210824b_RGB`: 2021-08-24; bbox -71.000, 41.362, -70.012, 41.675

## Pixel CRS of the tiles

- EPSG:4326: 1,194 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-henri-2021/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-69.9188, 41.2438))
ORDER BY datetime DESC LIMIT 1;
```
