# Agent guide: 2020 Nashville Tornado

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2020/nashville-tornado-2020/items.parquet` (NOAA folder `s3://noaa-eri-pds/2020_Nashville_Tornado/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20200307a_RGB`: 2020-03-07; bbox -87.025, 36.100, -85.425, 36.225

## Pixel CRS of the tiles

- EPSG:4326: 163 tiles

## Quirks of this event

- 163 tiles use lossy JPEG compression inside the GeoTIFF.
- 163 tiles have 3 bands and an internal mask band, which GDAL applies when reading; other software may show the masked collar as black. In the 2020 tiles sampled, the mask band's own overview levels mark every pixel valid, so even GDAL shows the collar black in a reduced-resolution read; treat pure black as fill there.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2020/nashville-tornado-2020/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-85.4375, 36.1375))
ORDER BY datetime DESC LIMIT 1;
```
