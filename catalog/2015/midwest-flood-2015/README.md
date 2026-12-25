# 2015 Midwest Flood: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after the 2015 Midwest Flood to support emergency response.

This collection holds 4,923 tiles (26.1 GB) from 10 flights on
7 days from 2016-01-03 to 2016-01-18, within longitude -92.900 to -89.287
and latitude 30.175 to 41.325. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Illinois (United States of America) 2,353; Louisiana (United States of America) 1,215; Mississippi (United States of America) 877; Arkansas (United States of America) 478.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20160103aRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160103argb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-03 | 306 | 3.1 GB | jpeg | 306 | 45 cm | EPSG:4269 |
| [20160103bRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160103brgb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-03 | 25 | 221 MB | jpeg | 25 | 46 cm | EPSG:4269 |
| [20160104aRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160104argb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-04 | 129 | 1.2 GB | jpeg | 129 | 44 cm | EPSG:4269 |
| [20160104bRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160104brgb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-04 | 2,224 | 984 MB | jpeg | 2,224 | 50 cm | EPSG:4269 |
| [20160113aRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160113argb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-13 | 183 | 1.7 GB | jpeg | 183 | 46 cm | EPSG:4269 |
| [20160115aRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160115argb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-15 | 207 | 1.2 GB | jpeg | 207 | 46 cm | EPSG:4269 |
| [20160116aRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160116argb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-16 | 102 | 594 MB | jpeg | 102 | 46 cm | EPSG:4269 |
| [20160116bRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160116brgb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-16 | 1,004 | 9.1 GB | jpeg | 1,004 | 46 cm | EPSG:4269 |
| [20160117aRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160117argb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-17 | 417 | 4.1 GB | jpeg | 417 | 46 cm | EPSG:4269 |
| [20160118aRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160118argb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-18 | 326 | 3.9 GB | jpeg | 326 | 46 cm | EPSG:4269 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-91.2625, 34.6875))
ORDER BY datetime DESC;
```

```sql
-- claim check: 4,923 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/items.parquet')
HAVING count(*) <> 4923 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 4,923 tiles use lossy JPEG compression inside the GeoTIFF.
- 4,923 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2015_Midwest_Flood/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/dec2015_midwestflood/index.html>.
How this index is built: [provenance](../../README.md#provenance).
