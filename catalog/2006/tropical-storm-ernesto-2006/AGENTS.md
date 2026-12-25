# Agent guide: Tropical Storm Ernesto (2006)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2006/tropical-storm-ernesto-2006/items.parquet` (NOAA folder `s3://noaa-eri-pds/2006_Tropical_Storm_Ernesto/`).

## Flights (`"eri:flight"`) and their dates

- `ERNESTO24561256_1_1`: 2006-09-02
- `ERNESTO24561256_1_2`: 2006-09-02
- `ERNESTO24561256_1_3`: 2006-09-02
- `ERNESTO24561256_1_4`: 2006-09-02
- `ERNESTO24561256_1_5`: 2006-09-02
- `ERNESTO24561256_1_6`: 2006-09-02
- `ERNESTO24561256_1_7`: 2006-09-02
- `ERNESTO24577601_2_1`: 2006-09-02
- `ERNESTO24577601_2_2`: 2006-09-02
- `ERNESTO24577601_2_3`: 2006-09-02
- `ERNESTO24577601_2_4`: 2006-09-02
- `ERNESTO24662276_3_1`: 2006-09-03
- `ERNESTO24662276_3_2`: 2006-09-03
- `ERNESTO24662276_3_3`: 2006-09-03
- `ERNESTO24662276_3_4`: 2006-09-03
- `ERNESTO24662276_3_5`: 2006-09-03
- `ERNESTO24662276_3_6`: 2006-09-03

## Pixel CRS of the tiles

- EPSG:26918: 1,087 tiles

## Quirks of this event

- 1,087 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,087 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 1,087 tiles carry a geotransform in UTM metres but declare no CRS (`proj:code` null). The UTM zone that places each tile on NOAA's footprint is in `eri:crs_inferred` (EPSG:26918, NAD83). Assign it before use, e.g. `gdal_translate -a_srs EPSG:<code>`. The footprints come from NOAA's index.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2006/tropical-storm-ernesto-2006/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-78.5292, 33.8688))
ORDER BY datetime DESC LIMIT 1;
```
