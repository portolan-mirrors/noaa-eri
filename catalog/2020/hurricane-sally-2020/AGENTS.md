# Agent guide: Hurricane Sally (2020)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/items.parquet` (NOAA folder `s3://noaa-eri-pds/2020_Hurricane_Sally/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20200918a_RGB`: 2020-09-18; bbox -87.325, 30.300, -86.350, 30.450
- `20200918b_NIR`: 2020-09-18; bbox -87.312, 30.314, -86.352, 30.433
- `20200918c_RGB`: 2020-09-18; bbox -87.775, 30.225, -86.725, 30.425
- `20200918d_NIR`: 2020-09-18; bbox -87.759, 30.227, -86.729, 30.409
- `20200919a_RGB`: 2020-09-19; bbox -88.100, 30.100, -86.700, 30.525
- `20200920a_RGB`: 2020-09-20; bbox -86.400, 30.200, -85.825, 30.425
- `20200920b_RGB`: 2020-09-20; bbox -85.775, 30.025, -85.575, 30.150
- `20200921a_RGB`: 2020-09-21; bbox -87.225, 30.025, -85.450, 30.575

## Pixel CRS of the tiles

- EPSG:4326: 1,948 tiles

## Quirks of this event

- 1,948 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,088 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 860 tiles have 3 bands and an internal mask band, which GDAL applies when reading; other software may show the masked collar as black. In the 2020 tiles sampled, the mask band's own overview levels mark every pixel valid, so even GDAL shows the collar black in a reduced-resolution read; treat pure black as fill there.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-86.3625, 30.3625))
ORDER BY datetime DESC LIMIT 1;
```
