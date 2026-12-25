# Agent guide: Hurricane Ike (2008)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-ike-2008/items.parquet` (NOAA folder `s3://noaa-eri-pds/2008_Hurricane_Ike/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `IKEC25880206_1_1`: 2008-09-14; bbox -96.231, 28.481, -95.101, 29.092
- `IKEC25880206_1_2`: 2008-09-14 to 2008-09-15; bbox -95.137, 29.074, -94.699, 29.649
- `IKEC25880206_1_3`: 2008-09-14; bbox -94.799, 29.350, -94.277, 29.610
- `IKEC25953620_2_1`: 2008-09-15; bbox -95.515, 29.724, -94.889, 29.774
- `IKEC25953620_2_2`: 2008-09-15; bbox -95.519, 29.687, -94.888, 29.739
- `IKEC25953620_2_3`: 2008-09-15; bbox -95.518, 29.497, -94.893, 29.708
- `IKEC25953620_2_4`: 2008-09-15; bbox -95.106, 29.219, -94.771, 29.503
- `IKEC25971222_3_1`: 2008-09-15; bbox -95.088, 29.170, -94.675, 29.709
- `IKEC25971222_3_2`: 2008-09-15; bbox -94.704, 29.437, -94.010, 29.721
- `IKEC25971222_3_3`: 2008-09-15; bbox -94.027, 29.658, -93.423, 29.986
- `IKEC25971222_3_4`: 2008-09-15; bbox -95.063, 29.149, -93.202, 30.112
- `IKEC26059012_4_1`: 2008-09-16; bbox -94.951, 29.357, -93.429, 29.832
- `IKEC26059012_4_2`: 2008-09-16; bbox -93.457, 29.601, -92.686, 29.838
- `IKEC26078816_5_1`: 2008-09-16 to 2008-09-17; bbox -94.905, 29.507, -94.024, 29.821
- `IKEC26078816_5_2`: 2008-09-16; bbox -94.037, 29.689, -93.333, 29.820
- `IKEC26158689_6_1`: 2008-09-17; bbox -94.996, 29.476, -94.481, 29.834
- `IKEC26158689_6_2`: 2008-09-17; bbox -94.694, 29.428, -93.330, 29.816
- `IKEC26176304_8_1`: 2008-09-17; bbox -95.203, 29.074, -94.629, 29.464
- `IKEC26176304_8_2`: 2008-09-17; bbox -95.096, 29.265, -94.892, 29.518
- `IKEC26176304_8_3`: 2008-09-17; bbox -95.057, 29.304, -94.872, 29.542
- `IKEC26184373_7_1`: 2008-09-17; bbox -95.459, 28.843, -95.045, 29.247

## Pixel CRS of the tiles

- EPSG:26915: 2,773 tiles

## Quirks of this event

- 2,773 tiles use lossy JPEG compression inside the GeoTIFF.
- 2,773 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 2,773 tiles carry a geotransform in UTM metres but declare no CRS (`proj:code` null). The UTM zone that places each tile on NOAA's footprint is in `eri:crs_inferred` (EPSG:26915, NAD83). Assign it before use, e.g. `gdal_translate -a_srs EPSG:<code>`. The footprints come from NOAA's index.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-ike-2008/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-96.22, 28.4915))
ORDER BY datetime DESC LIMIT 1;
```
