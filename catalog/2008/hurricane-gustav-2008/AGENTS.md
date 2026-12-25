# Agent guide: Hurricane Gustav (2008)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/items.parquet` (NOAA folder `s3://noaa-eri-pds/2008_Hurricane_Gustav/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `GUSTAVC24703808_1_1`: 2008-09-03; bbox -89.904, 29.203, -88.808, 30.070
- `GUSTAVC24757795_2_1`: 2008-09-03; bbox -90.868, 29.268, -88.265, 30.274
- `GUSTAVC24974234_3_1`: 2008-09-05; bbox -90.367, 29.047, -89.682, 29.429
- `GUSTAVC24974234_3_2`: 2008-09-05; bbox -90.669, 29.033, -90.127, 29.260
- `GUSTAVC25161006_5_1`: 2008-09-07; bbox -89.589, 30.148, -89.331, 30.301
- `GUSTAVC25161006_5_2`: 2008-09-07; bbox -88.350, 30.194, -88.004, 30.291

## Pixel CRS of the tiles

- EPSG:26915: 882 tiles

## Quirks of this event

- 882 tiles use lossy JPEG compression inside the GeoTIFF.
- 882 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 882 tiles carry a geotransform in UTM metres but declare no CRS (`proj:code` null). The UTM zone that places each tile on NOAA's footprint is in `eri:crs_inferred` (EPSG:26915, NAD83). Assign it before use, e.g. `gdal_translate -a_srs EPSG:<code>`. The footprints come from NOAA's index.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-88.8729, 30.06))
ORDER BY datetime DESC LIMIT 1;
```
