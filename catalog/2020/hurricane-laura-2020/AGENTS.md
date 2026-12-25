# Agent guide: Hurricane Laura (2020)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/items.parquet` (NOAA folder `s3://noaa-eri-pds/2020_Hurricane_Laura/`).

## Flights (`"eri:flight"`) and their dates

- `20200827a_RGB`: 2020-08-27
- `20200828a_RGB`: 2020-08-28
- `20200828c_RGB`: 2020-08-28
- `20200829a_RGB`: 2020-08-29
- `20200829b_RGB`: 2020-08-29
- `20200830a_RGB`: 2020-08-30
- `20200830b_RGB`: 2020-08-30
- `20200830c_RGB`: 2020-08-30
- `20200830d_RGB`: 2020-08-30
- `20200831a_RGB`: 2020-08-31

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
