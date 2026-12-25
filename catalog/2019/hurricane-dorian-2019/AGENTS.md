# Agent guide: Hurricane Dorian (2019)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/items.parquet` (NOAA folder `s3://noaa-eri-pds/2019_Hurricane_Dorian/`).

## Flights (`"eri:flight"`) and their dates

- `20190904a_RGB`: 2019-09-04
- `20190905a_RGB`: 2019-09-05
- `20190905b_RGB`: 2019-09-05
- `20190906a_RGB`: 2019-09-06
- `20190906b_RGB`: 2019-09-06
- `20190907a_RGB`: 2019-09-07
- `20190907b_RGB`: 2019-09-07
- `20190917a_RGB`: 2019-09-17
- `20190917b_RGB`: 2019-09-17
- `20190918a_RGB`: 2019-09-18
- `20190918b_RGB`: 2019-09-18
- `20190919a_RGB`: 2019-09-19
- `20190920a_RGB`: 2019-09-20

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
