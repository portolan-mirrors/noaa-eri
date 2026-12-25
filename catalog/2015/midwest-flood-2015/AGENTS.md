# Agent guide: 2015 Midwest Flood

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/items.parquet` (NOAA folder `s3://noaa-eri-pds/2015_Midwest_Flood/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20160103aRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-03; bbox -92.900, 34.050, -91.250, 35.375
- `20160103bRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-03; bbox -91.475, 33.950, -91.275, 34.125
- `20160104aRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-04; bbox -90.675, 39.700, -90.125, 40.200
- `20160104bRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-04; bbox -89.718, 40.552, -89.287, 41.325
- `20160113aRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-13; bbox -92.300, 30.900, -91.600, 31.375
- `20160115aRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-15; bbox -91.325, 33.500, -90.900, 34.075
- `20160116aRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-16; bbox -91.350, 33.225, -90.975, 33.500
- `20160116bRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-16; bbox -91.775, 30.950, -90.700, 33.075
- `20160117aRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-17; bbox -91.800, 30.575, -90.275, 33.075
- `20160118aRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-18; bbox -91.600, 30.175, -91.050, 30.875

## Pixel CRS of the tiles

- EPSG:4269: 4,923 tiles

## Quirks of this event

- 4,923 tiles use lossy JPEG compression inside the GeoTIFF.
- 4,923 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-91.2625, 34.6875))
ORDER BY datetime DESC LIMIT 1;
```
