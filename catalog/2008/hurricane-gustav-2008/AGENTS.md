# Agent guide: Hurricane Gustav (2008)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/items.parquet` (NOAA folder `s3://noaa-eri-pds/2008_Hurricane_Gustav/`).

## Flights (`"eri:flight"`) and their dates

- `GUSTAVC24703808_1_1`: 2008-09-03
- `GUSTAVC24757795_2_1`: 2008-09-03
- `GUSTAVC24974234_3_1`: 2008-09-05
- `GUSTAVC24974234_3_2`: 2008-09-05
- `GUSTAVC25161006_5_1`: 2008-09-07
- `GUSTAVC25161006_5_2`: 2008-09-07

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
