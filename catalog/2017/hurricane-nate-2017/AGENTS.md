# Agent guide: Hurricane Nate (2017)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-nate-2017/items.parquet` (NOAA folder `s3://noaa-eri-pds/2017_Hurricane_Nate/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20171010a_RGB`: 2017-10-10; bbox -90.075, 29.650, -87.650, 30.425

## Pixel CRS of the tiles

- EPSG:4326: 276 tiles

## Quirks of this event

- 276 tiles use lossy JPEG compression inside the GeoTIFF.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-nate-2017/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-87.6625, 30.2375))
ORDER BY datetime DESC LIMIT 1;
```
