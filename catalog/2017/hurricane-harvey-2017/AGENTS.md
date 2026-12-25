# Agent guide: Hurricane Harvey (2017)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/items.parquet` (NOAA folder `s3://noaa-eri-pds/2017_Hurricane_Harvey/`).

## Flights (`"eri:flight"`) and their dates

- `20170827_RGB`: 2017-08-27
- `20170828a_RGB`: 2017-08-28
- `20170828b_RGB`: 2017-08-28
- `20170829a_RGB`: 2017-08-29
- `20170829b_RGB`: 2017-08-29
- `20170830_RGB`: 2017-08-30
- `20170831a_RGB`: 2017-08-31
- `20170831b_RGB`: 2017-08-31
- `20170901a_RGB`: 2017-09-01
- `20170901b_RGB`: 2017-09-01
- `20170901c_RGB`: 2017-09-01
- `20170902a_RGB`: 2017-09-02
- `20170902b_RGB`: 2017-09-02
- `20170902c_RGB`: 2017-09-02
- `20170903a_RGB`: 2017-09-03

## Pixel CRS of the tiles

- EPSG:4326: 3,729 tiles

## Quirks of this event

- 3,729 tiles use lossy JPEG compression inside the GeoTIFF.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-97.1375, 26.0125))
ORDER BY datetime DESC LIMIT 1;
```
