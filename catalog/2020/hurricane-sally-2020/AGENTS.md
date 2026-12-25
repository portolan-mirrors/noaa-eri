# Agent guide: Hurricane Sally (2020)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/items.parquet` (NOAA folder `s3://noaa-eri-pds/2020_Hurricane_Sally/`).

## Flights (`"eri:flight"`) and their dates

- `20200918a_RGB`: 2020-09-18
- `20200918b_NIR`: 2020-09-18
- `20200918c_RGB`: 2020-09-18
- `20200918d_NIR`: 2020-09-18
- `20200919a_RGB`: 2020-09-19
- `20200920a_RGB`: 2020-09-20
- `20200920b_RGB`: 2020-09-20
- `20200921a_RGB`: 2020-09-21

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
