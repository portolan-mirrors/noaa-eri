# Agent guide: Hurricane Harvey (2017)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/items.parquet` (NOAA folder `s3://noaa-eri-pds/2017_Hurricane_Harvey/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20170827_RGB`: 2017-08-27; bbox -97.400, 26.000, -97.125, 27.625
- `20170828a_RGB`: 2017-08-28; bbox -97.500, 26.025, -97.125, 27.000
- `20170828b_RGB`: 2017-08-28; bbox -97.275, 27.525, -96.950, 28.150
- `20170829a_RGB`: 2017-08-29; bbox -97.300, 27.625, -96.975, 28.150
- `20170829b_RGB`: 2017-08-29; bbox -97.300, 27.650, -96.975, 28.150
- `20170830_RGB`: 2017-08-30; bbox -97.075, 27.775, -94.525, 29.950
- `20170831a_RGB`: 2017-08-31; bbox -95.950, 28.950, -94.850, 30.100
- `20170831b_RGB`: 2017-08-31; bbox -95.600, 29.675, -95.000, 29.825
- `20170901a_RGB`: 2017-09-01; bbox -94.500, 29.775, -93.800, 30.275
- `20170901b_RGB`: 2017-09-01; bbox -95.600, 29.575, -95.100, 29.975
- `20170901c_RGB`: 2017-09-01; bbox -94.750, 29.925, -93.625, 30.375
- `20170902a_RGB`: 2017-09-02; bbox -94.250, 29.900, -93.725, 30.600
- `20170902b_RGB`: 2017-09-02; bbox -95.275, 28.975, -94.175, 29.700
- `20170902c_RGB`: 2017-09-02; bbox -95.950, 29.600, -94.675, 30.350
- `20170903a_RGB`: 2017-09-03; bbox -96.075, 29.350, -94.900, 29.825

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
