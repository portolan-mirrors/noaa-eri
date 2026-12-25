# Agent guide: Hurricane Humberto (2007)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/items.parquet` (NOAA folder `s3://noaa-eri-pds/2007_Hurricane_Humberto/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `HUMBERTO25850113_1_1`: 2007-09-15; bbox -94.700, 29.426, -93.866, 30.114
- `HUMBERTO25850113_1_2`: 2007-09-15; bbox -94.138, 29.657, -93.827, 30.129
- `HUMBERTO25850113_1_3`: 2007-09-15; bbox -94.103, 29.670, -93.808, 30.140
- `HUMBERTO25948782_2_1`: 2007-09-16; bbox -95.275, 29.437, -93.877, 29.795
- `HUMBERTO25948782_2_2`: 2007-09-16; bbox -94.079, 29.694, -93.776, 30.157
- `HUMBERTO25948782_2_3`: 2007-09-16; bbox -94.043, 29.709, -93.752, 30.173

## Pixel CRS of the tiles

- EPSG:26915: 1,584 tiles

## Quirks of this event

- 1,584 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,584 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 1,584 tiles carry a geotransform in UTM metres but declare no CRS (`proj:code` null). The UTM zone that places each tile on NOAA's footprint is in `eri:crs_inferred` (EPSG:26915, NAD83). Assign it before use, e.g. `gdal_translate -a_srs EPSG:<code>`. The footprints come from NOAA's index.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-93.8781, 29.663))
ORDER BY datetime DESC LIMIT 1;
```
