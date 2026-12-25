# Agent guide: Hurricane Irma (2017)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-irma-2017/items.parquet` (NOAA folder `s3://noaa-eri-pds/2017_Hurricane_Irma/`).

## Flights (`"eri:flight"`) and their dates

- `20170911a_RGB`: 2017-09-11
- `20170911b_RGB`: 2017-09-11
- `20170912a_RGB`: 2017-09-12
- `20170913a_RGB`: 2017-09-13
- `20170913b_RGB`: 2017-09-13
- `20170914a_RGB`: 2017-09-14
- `20170914b_RGB`: 2017-09-14
- `20170914c_RGB`: 2017-09-14
- `20170915_16_USVI`: 2017-09-15
- `20170915a_RGB`: 2017-09-15
- `20170915b_RGB`: 2017-09-15
- `20170916a_RGB`: 2017-09-16
- `20170916b_RGB`: 2017-09-16
- `20170916c_RGB`: 2017-09-16
- `20170917a_RGB`: 2017-09-17
- `20170917b_RGB`: 2017-09-17
- `20170918a_RGB`: 2017-09-18

## Pixel CRS of the tiles

- EPSG:4326: 1,530 tiles

## Quirks of this event

- 1,530 tiles use lossy JPEG compression inside the GeoTIFF.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-irma-2017/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-81.6125, 24.5875))
ORDER BY datetime DESC LIMIT 1;
```
