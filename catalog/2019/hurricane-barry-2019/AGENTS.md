# Agent guide: Hurricane Barry (2019)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-barry-2019/items.parquet` (NOAA folder `s3://noaa-eri-pds/2019_Hurricane_Barry/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20190716a_RGB`: 2019-07-16; bbox -93.850, 29.175, -90.625, 30.125
- `20190717a_RGB`: 2019-07-17; bbox -90.050, 28.875, -89.025, 29.875
- `20190719a_RGB`: 2019-07-19; bbox -90.250, 29.050, -88.800, 30.275

## Pixel CRS of the tiles

- EPSG:4326: 671 tiles

## Quirks of this event

- 671 tiles use lossy JPEG compression inside the GeoTIFF.
- 671 tiles declare nodata 0. GDAL masks them by that value and ignores any alpha band, so true black pixels inside the image read as nodata too.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-barry-2019/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-90.6375, 29.1875))
ORDER BY datetime DESC LIMIT 1;
```
