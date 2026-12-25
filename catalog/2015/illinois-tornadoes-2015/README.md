# 2015 Illinois Tornadoes: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/illinois-tornadoes-2015/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after the 2015 Illinois Tornadoes to support emergency response.

This collection holds 171 tiles (9.2 GB) from 1 flight on
1 day from 2015-04-11 to 2015-04-11, within longitude -89.325 to -88.775
and latitude 41.775 to 42.275. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Illinois (United States of America) 171.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20150411a_RGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/illinois-tornadoes-2015/20150411a-rgb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2015-04-11 | 171 | 9.2 GB | jpeg | 171 | 22 cm | EPSG:4269 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2015/illinois-tornadoes-2015/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2015/illinois-tornadoes-2015/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-88.7875, 42.2375))
ORDER BY datetime DESC;
```

```sql
-- claim check: 171 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2015/illinois-tornadoes-2015/items.parquet')
HAVING count(*) <> 171 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 171 tiles use lossy JPEG compression inside the GeoTIFF.
- 171 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2015_Illinois_Tornadoes/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/apr2015_tornado/index.html>.
How this index is built: [provenance](../../README.md#provenance).
