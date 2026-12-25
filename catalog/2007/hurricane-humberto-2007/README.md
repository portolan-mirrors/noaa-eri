# Hurricane Humberto (2007): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Humberto (2007) to support emergency response.

This collection holds 1,584 tiles (5.7 GB) from 6 flights on
2 days from 2007-09-15 to 2007-09-16, within longitude -95.275 to -93.752
and latitude 29.426 to 30.173. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Texas (United States of America) 1,286; Louisiana (United States of America) 198; off the 1:10m coastline 100.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [HUMBERTO25850113_1_1](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/humberto25850113-1-1/catalog.json) | 2007-09-15 | 261 | 796 MB | jpeg | 261 | 50 cm | EPSG:26915 |
| [HUMBERTO25850113_1_2](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/humberto25850113-1-2/catalog.json) | 2007-09-15 | 299 | 1.1 GB | jpeg | 299 | 50 cm | EPSG:26915 |
| [HUMBERTO25850113_1_3](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/humberto25850113-1-3/catalog.json) | 2007-09-15 | 198 | 653 MB | jpeg | 198 | 50 cm | EPSG:26915 |
| [HUMBERTO25948782_2_1](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/humberto25948782-2-1/catalog.json) | 2007-09-16 | 291 | 979 MB | jpeg | 291 | 50 cm | EPSG:26915 |
| [HUMBERTO25948782_2_2](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/humberto25948782-2-2/catalog.json) | 2007-09-16 | 291 | 1.2 GB | jpeg | 291 | 50 cm | EPSG:26915 |
| [HUMBERTO25948782_2_3](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/humberto25948782-2-3/catalog.json) | 2007-09-16 | 244 | 1.0 GB | jpeg | 244 | 50 cm | EPSG:26915 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-93.8781, 29.663))
ORDER BY datetime DESC;
```

```sql
-- claim check: 1,584 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/items.parquet')
HAVING count(*) <> 1584 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 1,584 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,584 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 1,584 tiles carry a geotransform in UTM metres but declare no CRS (`proj:code` null). The UTM zone that places each tile on NOAA's footprint is in `eri:crs_inferred` (EPSG:26915, NAD83). Assign it before use, e.g. `gdal_translate -a_srs EPSG:<code>`. The footprints come from NOAA's index.
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2007_Hurricane_Humberto/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/humberto/index.html>.
How this index is built: [provenance](../../README.md#provenance).
