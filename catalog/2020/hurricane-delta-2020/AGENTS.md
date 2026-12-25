# Agent guide: Hurricane Delta (2020)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-delta-2020/items.parquet` (NOAA folder `s3://noaa-eri-pds/2020_Hurricane_Delta/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20201010a_RGB`: 2020-10-10; bbox -93.475, 29.875, -93.000, 30.375
- `20201010b_RGB`: 2020-10-10; bbox -94.800, 29.300, -92.750, 29.925
- `20201010c_RGB`: 2020-10-10; bbox -93.400, 29.500, -92.100, 30.275
- `20201011a_RGB`: 2020-10-11; bbox -92.700, 29.625, -91.975, 30.275

## Pixel CRS of the tiles

- EPSG:4326: 1,233 tiles

## Quirks of this event

- 1,233 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,233 tiles have 3 bands and an internal mask band, which GDAL applies when reading; other software may show the masked collar as black. In the 2020 tiles sampled, the mask band's own overview levels mark every pixel valid, so even GDAL shows the collar black in a reduced-resolution read; treat pure black as fill there.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-delta-2020/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-93.0125, 30.1875))
ORDER BY datetime DESC LIMIT 1;
```
