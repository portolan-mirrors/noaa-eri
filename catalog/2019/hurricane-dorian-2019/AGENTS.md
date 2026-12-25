# Agent guide: Hurricane Dorian (2019)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/items.parquet` (NOAA folder `s3://noaa-eri-pds/2019_Hurricane_Dorian/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20190904a_RGB`: 2019-09-04; bbox -80.300, 25.275, -80.100, 25.950
- `20190905a_RGB`: 2019-09-05; bbox -81.700, 25.975, -80.000, 31.750
- `20190905b_RGB`: 2019-09-05; bbox -81.725, 26.025, -80.000, 31.750
- `20190906a_RGB`: 2019-09-06; bbox -81.225, 31.525, -80.400, 32.600
- `20190906b_RGB`: 2019-09-06; bbox -80.375, 32.450, -77.925, 33.950
- `20190907a_RGB`: 2019-09-07; bbox -76.325, 35.050, -75.425, 37.000
- `20190907b_RGB`: 2019-09-07; bbox -78.000, 33.800, -75.975, 35.100
- `20190917a_RGB`: 2019-09-17; bbox -78.300, 26.475, -77.575, 26.950
- `20190917b_RGB`: 2019-09-17; bbox -79.025, 26.450, -78.275, 26.750
- `20190918a_RGB`: 2019-09-18; bbox -77.650, 26.525, -77.125, 26.975
- `20190918b_RGB`: 2019-09-18; bbox -77.175, 26.450, -76.925, 26.675
- `20190919a_RGB`: 2019-09-19; bbox -77.575, 25.950, -76.950, 26.975
- `20190920a_RGB`: 2019-09-20; bbox -78.450, 26.200, -77.050, 27.300

## Pixel CRS of the tiles

- EPSG:4326: 3,754 tiles

## Quirks of this event

- 3,754 tiles use lossy JPEG compression inside the GeoTIFF.
- 3,754 tiles declare nodata 0. GDAL masks them by that value and ignores any alpha band, so true black pixels inside the image read as nodata too.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-80.1125, 25.7875))
ORDER BY datetime DESC LIMIT 1;
```
