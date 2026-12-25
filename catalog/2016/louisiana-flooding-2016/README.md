# 2016 Louisiana Flooding: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after the 2016 Louisiana Flooding to support emergency response.

This collection holds 2,644 tiles (41.7 GB) from 4 flights on
3 days from 2016-08-14 to 2016-08-18, within longitude -92.875 to -90.225
and latitude 29.650 to 30.975. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Louisiana (United States of America) 2,618; off the 1:10m coastline 26.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20160814a_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/20160814a-jpegtiles-gcs-nad83/catalog.json) | 2016-08-14 | 444 | 7.2 GB | jpeg | 444 | 33 cm | EPSG:4269 |
| [20160815aJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/20160815ajpegtiles-gcs-nad83/catalog.json) | 2016-08-15 | 195 | 3.2 GB | jpeg | 195 | 33 cm | EPSG:4269 |
| [20160815obOblique](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/20160815oboblique/catalog.json) | 2016-08-15 | 1,801 | 26.0 GB | jpeg | 1,801 | n/a | none |
| [20160818aJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/20160818ajpegtiles-gcs-nad83/catalog.json) | 2016-08-18 | 204 | 5.3 GB | jpeg | 204 | 33 cm | EPSG:4269 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-91.8625, 30.2125))
ORDER BY datetime DESC;
```

```sql
-- claim check: 2,644 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/items.parquet')
HAVING count(*) <> 2644 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 2,644 tiles use lossy JPEG compression inside the GeoTIFF.
- 2,644 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 1,801 tiles are oblique photos with no geotransform (`eri:georeferencing` = none). Their footprints are NOAA's approximate bounding boxes; they are not map-projected, and the overview leaves them out.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2016_Louisiana_Flooding/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/aug2016_lafloods/index.html>.
How this index is built: [provenance](../../README.md#provenance).
