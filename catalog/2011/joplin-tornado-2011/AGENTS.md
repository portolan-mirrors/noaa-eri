# Agent guide: 2011 Joplin Tornado

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2011/joplin-tornado-2011/items.parquet` (NOAA folder `s3://noaa-eri-pds/2011_Joplin_Tornado/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `may24JPEGtiles_UTMZone15`: 2011-05-24; bbox -94.689, 37.034, -94.405, 37.106
- `may26JPEGtiles_UTMZone15`: 2011-05-26; bbox -94.659, 36.949, -94.178, 37.083

## Pixel CRS of the tiles

- EPSG:26915: 61 tiles

## Quirks of this event

- 61 tiles use lossy JPEG compression inside the GeoTIFF.
- 61 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 61 tiles carry a geotransform in UTM metres but declare no CRS (`proj:code` null). The UTM zone that places each tile on NOAA's footprint is in `eri:crs_inferred` (EPSG:26915, NAD83). Assign it before use, e.g. `gdal_translate -a_srs EPSG:<code>`. The footprints come from NOAA's index.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2011/joplin-tornado-2011/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-94.6727, 37.0457))
ORDER BY datetime DESC LIMIT 1;
```
