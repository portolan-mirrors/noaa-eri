# Agent guide: Hurricane Maria (2017)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-maria-2017/items.parquet` (NOAA folder `s3://noaa-eri-pds/2017_Hurricane_Maria/`).

## Flights (`"eri:flight"`) and their dates

- `20170922a_RGB`: 2017-09-22
- `20170923a_RGB`: 2017-09-23
- `20170923b_RGB`: 2017-09-23
- `20170924a_RGB`: 2017-09-24
- `20170924b_RGB`: 2017-09-24
- `20170925a_RGB`: 2017-09-25
- `20170926a_RGB`: 2017-09-26
- `20170926b_RGB`: 2017-09-26

## Pixel CRS of the tiles

- EPSG:4326: 590 tiles

## Quirks of this event

- 590 tiles use lossy JPEG compression inside the GeoTIFF.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-maria-2017/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-64.5625, 17.7375))
ORDER BY datetime DESC LIMIT 1;
```
