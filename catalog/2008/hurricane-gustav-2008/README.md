# Hurricane Gustav (2008): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Gustav (2008) to support emergency response.

This collection holds 882 tiles (4.3 GB) from 6 flights on
3 days from 2008-09-03 to 2008-09-07, within longitude -90.868 to -88.004
and latitude 29.033 to 30.301. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Louisiana (United States of America) 476; Mississippi (United States of America) 178; Alabama (United States of America) 65; off the 1:10m coastline 163.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [GUSTAVC24703808_1_1](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/gustavc24703808-1-1/catalog.json) | 2008-09-03 | 220 | 837 MB | jpeg | 220 | 35 cm | EPSG:26915 |
| [GUSTAVC24757795_2_1](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/gustavc24757795-2-1/catalog.json) | 2008-09-03 | 218 | 962 MB | jpeg | 218 | 35 cm | EPSG:26915 |
| [GUSTAVC24974234_3_1](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/gustavc24974234-3-1/catalog.json) | 2008-09-05 | 143 | 700 MB | jpeg | 143 | 35 cm | EPSG:26915 |
| [GUSTAVC24974234_3_2](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/gustavc24974234-3-2/catalog.json) | 2008-09-05 | 166 | 918 MB | jpeg | 166 | 35 cm | EPSG:26915 |
| [GUSTAVC25161006_5_1](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/gustavc25161006-5-1/catalog.json) | 2008-09-07 | 61 | 459 MB | jpeg | 61 | 35 cm | EPSG:26915 |
| [GUSTAVC25161006_5_2](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/gustavc25161006-5-2/catalog.json) | 2008-09-07 | 74 | 449 MB | jpeg | 74 | 35 cm | EPSG:26915 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-88.8729, 30.06))
ORDER BY datetime DESC;
```

```sql
-- claim check: 882 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/items.parquet')
HAVING count(*) <> 882 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 882 tiles use lossy JPEG compression inside the GeoTIFF.
- 882 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 882 tiles carry a geotransform in UTM metres but declare no CRS (`proj:code` null). The UTM zone that places each tile on NOAA's footprint is in `eri:crs_inferred` (EPSG:26915, NAD83). Assign it before use, e.g. `gdal_translate -a_srs EPSG:<code>`. The footprints come from NOAA's index.
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2008_Hurricane_Gustav/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/gustav/index.html>.
How this index is built: [provenance](../../README.md#provenance).
