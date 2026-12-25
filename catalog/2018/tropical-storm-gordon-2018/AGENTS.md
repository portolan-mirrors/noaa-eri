# Agent guide: Tropical Storm Gordon (2018)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2018/tropical-storm-gordon-2018/items.parquet` (NOAA folder `s3://noaa-eri-pds/2018_Tropical_Storm_Gordon/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20180906a_RGB`: 2018-09-06; bbox -88.050, 29.975, -85.500, 30.425
- `20180907a_RGB`: 2018-09-07; bbox -89.450, 30.175, -88.050, 30.450

## Pixel CRS of the tiles

- EPSG:4326: 374 tiles

## Quirks of this event

- 374 tiles use lossy JPEG compression inside the GeoTIFF.
- 374 tiles declare nodata 0. GDAL masks them by that value and ignores any alpha band, so true black pixels inside the image read as nodata too.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2018/tropical-storm-gordon-2018/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-85.5125, 29.9875))
ORDER BY datetime DESC LIMIT 1;
```
