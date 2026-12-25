# Agent guide: Hurricane Florence (2018)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/items.parquet` (NOAA folder `s3://noaa-eri-pds/2018_Hurricane_Florence/`).

## Flights (`"eri:flight"`) and their dates

- `20180915a_RGB`: 2018-09-15
- `20180916a_RGB`: 2018-09-16
- `20180916b_RGB`: 2018-09-16
- `20180917a_RGB`: 2018-09-17
- `20180918a_RGB`: 2018-09-18
- `20180919a_RGB`: 2018-09-19
- `20180919b_RGB`: 2018-09-19
- `20180919c_RGB`: 2018-09-19
- `20180920a_RGB`: 2018-09-20
- `20180920b_RGB`: 2018-09-20
- `20180920c_RGB`: 2018-09-20
- `20180921a_RGB`: 2018-09-21
- `20180921b_RGB`: 2018-09-21
- `20180922a_RGB`: 2018-09-22
- `20180922b_RGB`: 2018-09-22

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
