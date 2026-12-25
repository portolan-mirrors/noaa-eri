# Agent guide: 2015 Illinois Tornadoes

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2015/illinois-tornadoes-2015/items.parquet` (NOAA folder `s3://noaa-eri-pds/2015_Illinois_Tornadoes/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20150411a_RGB_NADIR_JpegTiles_GCS_NAD83`: 2015-04-11; bbox -89.325, 41.775, -88.775, 42.275

## Pixel CRS of the tiles

- EPSG:4269: 171 tiles

## Quirks of this event

- 171 tiles use lossy JPEG compression inside the GeoTIFF.
- 171 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2015/illinois-tornadoes-2015/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-88.7875, 42.2375))
ORDER BY datetime DESC LIMIT 1;
```
