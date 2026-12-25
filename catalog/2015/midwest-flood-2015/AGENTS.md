# Agent guide: 2015 Midwest Flood

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/items.parquet` (NOAA folder `s3://noaa-eri-pds/2015_Midwest_Flood/`).

## Flights (`"eri:flight"`) and their dates

- `20160103aRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-03
- `20160103bRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-03
- `20160104aRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-04
- `20160104bRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-04
- `20160113aRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-13
- `20160115aRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-15
- `20160116aRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-16
- `20160116bRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-16
- `20160117aRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-17
- `20160118aRGB_NADIR_JpegTiles_GCS_NAD83`: 2016-01-18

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
