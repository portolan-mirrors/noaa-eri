# Agent guide: Hurricane Maria (2017)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-maria-2017/items.parquet` (NOAA folder `s3://noaa-eri-pds/2017_Hurricane_Maria/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20170922a_RGB`: 2017-09-22; bbox -65.075, 17.650, -64.550, 18.400
- `20170923a_RGB`: 2017-09-23; bbox -64.925, 17.650, -64.550, 17.775
- `20170923b_RGB`: 2017-09-23; bbox -64.925, 17.700, -64.625, 17.800
- `20170924a_RGB`: 2017-09-24; bbox -65.900, 17.975, -65.225, 18.375
- `20170924b_RGB`: 2017-09-24; bbox -66.775, 18.175, -65.575, 18.500
- `20170925a_RGB`: 2017-09-25; bbox -65.825, 18.075, -65.600, 18.425
- `20170926a_RGB`: 2017-09-26; bbox -66.950, 17.900, -65.700, 18.225
- `20170926b_RGB`: 2017-09-26; bbox -65.875, 18.075, -65.425, 18.250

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
