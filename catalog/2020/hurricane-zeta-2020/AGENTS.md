# Agent guide: Hurricane Zeta (2020)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-zeta-2020/items.parquet` (NOAA folder `s3://noaa-eri-pds/2020_Hurricane_Zeta/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20201029a_RGB`: 2020-10-29; bbox -90.375, 29.025, -88.050, 30.450
- `20201029b_RGB`: 2020-10-29; bbox -88.900, 30.200, -88.050, 30.475
- `20201029c_RGB`: 2020-10-29; bbox -91.025, 28.850, -88.400, 30.475
- `20201030a_RGB`: 2020-10-30; bbox -90.300, 28.925, -88.900, 30.025
- `20201030b_RGB`: 2020-10-30; bbox -89.500, 30.175, -87.325, 30.700

## Pixel CRS of the tiles

- EPSG:4326: 1,856 tiles

## Quirks of this event

- 1,856 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,856 tiles have 3 bands and an internal mask band, which GDAL applies when reading; other software may show the masked collar as black. In the 2020 tiles sampled, the mask band's own overview levels mark every pixel valid, so even GDAL shows the collar black in a reduced-resolution read; treat pure black as fill there.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-zeta-2020/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-88.0625, 30.2375))
ORDER BY datetime DESC LIMIT 1;
```
