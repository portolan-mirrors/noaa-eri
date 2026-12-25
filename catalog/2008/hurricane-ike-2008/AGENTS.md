# Agent guide: Hurricane Ike (2008)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-ike-2008/items.parquet` (NOAA folder `s3://noaa-eri-pds/2008_Hurricane_Ike/`).

## Flights (`"eri:flight"`) and their dates

- `IKEC25880206_1_1`: 2008-09-14
- `IKEC25880206_1_2`: 2008-09-14 to 2008-09-15
- `IKEC25880206_1_3`: 2008-09-14
- `IKEC25953620_2_1`: 2008-09-15
- `IKEC25953620_2_2`: 2008-09-15
- `IKEC25953620_2_3`: 2008-09-15
- `IKEC25953620_2_4`: 2008-09-15
- `IKEC25971222_3_1`: 2008-09-15
- `IKEC25971222_3_2`: 2008-09-15
- `IKEC25971222_3_3`: 2008-09-15
- `IKEC25971222_3_4`: 2008-09-15
- `IKEC26059012_4_1`: 2008-09-16
- `IKEC26059012_4_2`: 2008-09-16
- `IKEC26078816_5_1`: 2008-09-16 to 2008-09-17
- `IKEC26078816_5_2`: 2008-09-16
- `IKEC26158689_6_1`: 2008-09-17
- `IKEC26158689_6_2`: 2008-09-17
- `IKEC26176304_8_1`: 2008-09-17
- `IKEC26176304_8_2`: 2008-09-17
- `IKEC26176304_8_3`: 2008-09-17
- `IKEC26184373_7_1`: 2008-09-17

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
