# Agent guide: Hurricane Irene (2011)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/items.parquet` (NOAA folder `s3://noaa-eri-pds/2011_Hurricane_Irene/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `aug28JPEGtiles_UTMZone18`: 2011-08-28; bbox -77.129, 34.556, -75.440, 36.368
- `aug29JPEGtiles_UTMZone18`: 2011-08-29; bbox -75.427, 37.811, -75.028, 38.827
- `aug30JPEGtiles_UTMZone18`: 2011-08-30; bbox -75.924, 36.299, -75.779, 36.683
- `aug31JPEGtiles_UTMZone18`: 2011-08-31; bbox -76.011, 36.637, -75.894, 36.952

## Pixel CRS of the tiles

- EPSG:26918: 415 tiles

## Quirks of this event

- 415 tiles use lossy JPEG compression inside the GeoTIFF.
- 415 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 415 tiles carry a geotransform in UTM metres but declare no CRS (`proj:code` null). The UTM zone that places each tile on NOAA's footprint is in `eri:crs_inferred` (EPSG:26918, NAD83). Assign it before use, e.g. `gdal_translate -a_srs EPSG:<code>`. The footprints come from NOAA's index.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-77.1141, 34.6499))
ORDER BY datetime DESC LIMIT 1;
```
