# Agent guide: Hurricane Irma (2017)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-irma-2017/items.parquet` (NOAA folder `s3://noaa-eri-pds/2017_Hurricane_Irma/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20170911a_RGB`: 2017-09-11; bbox -81.850, 24.525, -81.600, 24.625
- `20170911b_RGB`: 2017-09-11; bbox -82.400, 25.875, -81.700, 27.000
- `20170912a_RGB`: 2017-09-12; bbox -81.325, 24.625, -80.200, 25.425
- `20170913a_RGB`: 2017-09-13; bbox -81.675, 24.550, -81.050, 24.775
- `20170913b_RGB`: 2017-09-13; bbox -82.125, 25.775, -81.300, 26.925
- `20170914a_RGB`: 2017-09-14; bbox -81.500, 31.100, -80.375, 32.450
- `20170914b_RGB`: 2017-09-14; bbox -81.850, 30.050, -81.450, 30.450
- `20170914c_RGB`: 2017-09-14; bbox -81.450, 29.050, -80.900, 30.550
- `20170915_16_USVI`: 2017-09-15; bbox -65.075, 18.275, -64.650, 18.400
- `20170915a_RGB`: 2017-09-15; bbox -81.275, 26.975, -81.000, 27.200
- `20170915b_RGB`: 2017-09-15; bbox -65.000, 18.275, -64.650, 18.400
- `20170916a_RGB`: 2017-09-16; bbox -81.175, 26.275, -80.800, 27.200
- `20170916b_RGB`: 2017-09-16; bbox -65.075, 18.275, -64.650, 18.400
- `20170916c_RGB`: 2017-09-16; bbox -81.125, 25.950, -80.800, 26.325
- `20170917a_RGB`: 2017-09-17; bbox -64.925, 17.650, -64.575, 17.750
- `20170917b_RGB`: 2017-09-17; bbox -80.875, 25.950, -80.725, 26.275
- `20170918a_RGB`: 2017-09-18; bbox -64.925, 17.650, -64.550, 17.800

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
