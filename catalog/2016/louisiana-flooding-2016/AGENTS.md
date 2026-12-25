# Agent guide: 2016 Louisiana Flooding

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/items.parquet` (NOAA folder `s3://noaa-eri-pds/2016_Louisiana_Flooding/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20160814a_JpegTiles_GCS_NAD83`: 2016-08-14; bbox -92.875, 29.650, -91.850, 30.650
- `20160815aJpegTiles_GCS_NAD83`: 2016-08-15; bbox -91.125, 30.225, -90.225, 30.975
- `20160815obOblique`: 2016-08-15; bbox -91.124, 30.222, -90.235, 30.954
- `20160818aJpegTiles_GCS_NAD83`: 2016-08-18; bbox -91.150, 30.125, -90.500, 30.550

## Pixel CRS of the tiles

- EPSG:4269: 843 tiles
- none: 1,801 tiles

## Quirks of this event

- 2,644 tiles use lossy JPEG compression inside the GeoTIFF.
- 2,644 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 1,801 tiles are oblique photos with no geotransform (`eri:georeferencing` = none). Their footprints are NOAA's approximate bounding boxes; they are not map-projected, and the overview leaves them out.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-91.8625, 30.2125))
ORDER BY datetime DESC LIMIT 1;
```
