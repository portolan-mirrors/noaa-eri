# Agent guide: Hurricane Laura (2020)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/items.parquet` (NOAA folder `s3://noaa-eri-pds/2020_Hurricane_Laura/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20200827a_RGB`: 2020-08-27; bbox -89.625, 28.900, -88.775, 30.075
- `20200828a_RGB`: 2020-08-28; bbox -93.425, 29.450, -91.650, 30.125
- `20200828c_RGB`: 2020-08-28; bbox -94.175, 29.625, -93.425, 30.175
- `20200829a_RGB`: 2020-08-29; bbox -94.525, 29.475, -93.800, 29.875
- `20200829b_RGB`: 2020-08-29; bbox -94.000, 29.675, -92.925, 30.125
- `20200830a_RGB`: 2020-08-30; bbox -93.375, 29.925, -91.900, 30.275
- `20200830b_RGB`: 2020-08-30; bbox -93.125, 29.450, -91.775, 30.000
- `20200830c_RGB`: 2020-08-30; bbox -93.750, 29.675, -93.075, 30.400
- `20200830d_RGB`: 2020-08-30; bbox -93.750, 29.450, -91.800, 30.425
- `20200831a_RGB`: 2020-08-31; bbox -92.925, 29.625, -92.275, 29.850

## Pixel CRS of the tiles

- EPSG:4326: 2,362 tiles

## Quirks of this event

- 2,362 tiles use lossy JPEG compression inside the GeoTIFF.
- 2,362 tiles have 3 bands and an internal mask band, which GDAL applies when reading; other software may show the masked collar as black. In the 2020 tiles sampled, the mask band's own overview levels mark every pixel valid, so even GDAL shows the collar black in a reduced-resolution read; treat pure black as fill there.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-88.7875, 29.8875))
ORDER BY datetime DESC LIMIT 1;
```
