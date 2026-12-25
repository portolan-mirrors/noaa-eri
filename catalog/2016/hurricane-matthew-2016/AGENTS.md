# Agent guide: Hurricane Matthew (2016)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/items.parquet` (NOAA folder `s3://noaa-eri-pds/2016_Hurricane_Matthew/`).

## Flights (`"eri:flight"`) and their dates

- `20161007aOblique`: 2016-10-07
- `20161008aOblique`: 2016-10-08
- `20161008bOblique`: 2016-10-08
- `20161009aOblique`: 2016-10-09
- `20161010aOblique`: 2016-10-10
- `20161011_RGB_JpegTiles_GCS_NAD83`: 2016-10-11
- `20161013_RGB_JpegTiles_GCS_NAD83`: 2016-10-13
- `20161014_RGB_JpegTiles_GCS_NAD83`: 2016-10-14
- `20161015_RGB_JpegTiles_GCS_NAD83`: 2016-10-15
- `20161016_RGB_JpegTiles_GCS_NAD83`: 2016-10-16

## Pixel CRS of the tiles

- EPSG:4269: 1,045 tiles
- none: 5,177 tiles

## Quirks of this event

- 6,222 tiles use lossy JPEG compression inside the GeoTIFF.
- 6,222 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 5,177 tiles are oblique photos with no geotransform (`eri:georeferencing` = none). Their footprints are NOAA's approximate bounding boxes; they are not map-projected, and the overview leaves them out.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-80.5138, 25.0084))
ORDER BY datetime DESC LIMIT 1;
```
