# Agent guide: Hurricane Florence (2018)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/items.parquet` (NOAA folder `s3://noaa-eri-pds/2018_Hurricane_Florence/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20180915a_RGB`: 2018-09-15; bbox -76.000, 35.700, -75.475, 36.950
- `20180916a_RGB`: 2018-09-16; bbox -80.000, 32.625, -78.375, 33.925
- `20180916b_RGB`: 2018-09-16; bbox -79.900, 32.725, -79.625, 32.975
- `20180917a_RGB`: 2018-09-17; bbox -79.200, 33.375, -75.450, 35.725
- `20180918a_RGB`: 2018-09-18; bbox -78.525, 33.850, -77.725, 34.900
- `20180919a_RGB`: 2018-09-19; bbox -78.175, 34.650, -76.075, 35.700
- `20180919b_RGB`: 2018-09-19; bbox -77.950, 34.000, -76.500, 35.400
- `20180919c_RGB`: 2018-09-19; bbox -79.400, 33.750, -78.900, 34.850
- `20180920a_RGB`: 2018-09-20; bbox -78.000, 34.000, -76.500, 35.675
- `20180920b_RGB`: 2018-09-20; bbox -79.025, 34.275, -78.175, 34.700
- `20180920c_RGB`: 2018-09-20; bbox -79.425, 33.075, -77.000, 35.675
- `20180921a_RGB`: 2018-09-21; bbox -79.075, 34.975, -78.800, 35.225
- `20180921b_RGB`: 2018-09-21; bbox -78.875, 34.400, -78.075, 35.125
- `20180922a_RGB`: 2018-09-22; bbox -78.850, 34.525, -78.450, 34.800
- `20180922b_RGB`: 2018-09-22; bbox -78.350, 34.350, -78.075, 34.525

## Pixel CRS of the tiles

- EPSG:4326: 2,663 tiles

## Quirks of this event

- 2,663 tiles use lossy JPEG compression inside the GeoTIFF.
- 2,663 tiles declare nodata 0. GDAL masks them by that value and ignores any alpha band, so true black pixels inside the image read as nodata too.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-75.4875, 35.7125))
ORDER BY datetime DESC LIMIT 1;
```
