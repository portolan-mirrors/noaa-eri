# Agent guide: Hurricane Michael (2018)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/items.parquet` (NOAA folder `s3://noaa-eri-pds/2018_Hurricane_Michael/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20181011a_RGB`: 2018-10-11; bbox -88.050, 29.575, -84.700, 30.475
- `20181012a_RGB`: 2018-10-12; bbox -85.550, 29.825, -84.800, 30.850
- `20181012b_RGB`: 2018-10-12; bbox -85.400, 30.350, -84.150, 31.225
- `20181013a_RGB`: 2018-10-13; bbox -86.150, 29.075, -83.000, 30.825
- `20181014a_RGB`: 2018-10-14; bbox -86.550, 29.725, -84.350, 30.900

## Pixel CRS of the tiles

- EPSG:4326: 2,685 tiles

## Quirks of this event

- 2,685 tiles use lossy JPEG compression inside the GeoTIFF.
- 2,685 tiles declare nodata 0. GDAL masks them by that value and ignores any alpha band, so true black pixels inside the image read as nodata too.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-84.7125, 29.7125))
ORDER BY datetime DESC LIMIT 1;
```
