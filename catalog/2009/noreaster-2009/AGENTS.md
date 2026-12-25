# Agent guide: 2009 Nor'easter

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2009/noreaster-2009/items.parquet` (NOAA folder `s3://noaa-eri-pds/2009_NorEaster/`).

## Flights (`"eri:flight"`) and their dates

- `Final_C1_images`: 2009-11-15
- `Final_C2_images`: 2009-11-15
- `nov15_images`: 2009-11-15
- `nov16_images`: 2009-11-16

## Pixel CRS of the tiles

- EPSG:26918: 1,133 tiles

## Quirks of this event

- 1,133 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,133 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 1,133 tiles carry a geotransform in UTM metres but declare no CRS (`proj:code` null). The UTM zone that places each tile on NOAA's footprint is in `eri:crs_inferred` (EPSG:26918, NAD83). Assign it before use, e.g. `gdal_translate -a_srs EPSG:<code>`. The footprints come from NOAA's index.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2009/noreaster-2009/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-76.3612, 36.9145))
ORDER BY datetime DESC LIMIT 1;
```
