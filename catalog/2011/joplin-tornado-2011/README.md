# 2011 Joplin Tornado: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2011/joplin-tornado-2011/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after the 2011 Joplin Tornado to support emergency response.

This collection holds 61 tiles (2.1 GB) from 2 flights on
2 days from 2011-05-24 to 2011-05-26, within longitude -94.689 to -94.178
and latitude 36.949 to 37.106. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Missouri (United States of America) 54; Kansas (United States of America) 7.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [may24JPEGtiles_UTMZone15](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2011/joplin-tornado-2011/may24jpegtiles-utmzone15/catalog.json) | 2011-05-24 | 30 | 1.0 GB | jpeg | 30 | 25 cm | EPSG:26915 |
| [may26JPEGtiles_UTMZone15](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2011/joplin-tornado-2011/may26jpegtiles-utmzone15/catalog.json) | 2011-05-26 | 31 | 1.1 GB | jpeg | 31 | 25 cm | EPSG:26915 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2011/joplin-tornado-2011/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2011/joplin-tornado-2011/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-94.6727, 37.0457))
ORDER BY datetime DESC;
```

```sql
-- claim check: 61 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2011/joplin-tornado-2011/items.parquet')
HAVING count(*) <> 61 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 61 tiles use lossy JPEG compression inside the GeoTIFF.
- 61 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 61 tiles carry a geotransform in UTM metres but declare no CRS (`proj:code` null). The UTM zone that places each tile on NOAA's footprint is in `eri:crs_inferred` (EPSG:26915, NAD83). Assign it before use, e.g. `gdal_translate -a_srs EPSG:<code>`. The footprints come from NOAA's index.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2011_Joplin_Tornado/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/joplin/index.html>.
How this index is built: [provenance](../../README.md#provenance).
