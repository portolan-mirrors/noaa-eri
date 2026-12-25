# Hurricane Matthew (2016): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Matthew (2016) to support emergency response.

This collection holds 6,222 tiles (124.1 GB) from 10 flights on
9 days from 2016-10-07 to 2016-10-16, within longitude -81.699 to -75.457
and latitude 25.005 to 36.930. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Florida (United States of America) 2,836; North Carolina (United States of America) 1,636; South Carolina (United States of America) 899; Georgia (United States of America) 270; Virginia (United States of America) 92; off the 1:10m coastline 489.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20161007aOblique](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/20161007aoblique/catalog.json) | 2016-10-07 | 581 | 10.1 GB | jpeg | 581 | n/a | none |
| [20161008aOblique](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/20161008aoblique/catalog.json) | 2016-10-08 | 1,474 | 21.6 GB | jpeg | 1,474 | n/a | none |
| [20161008bOblique](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/20161008boblique/catalog.json) | 2016-10-08 | 1,014 | 18.5 GB | jpeg | 1,014 | n/a | none |
| [20161009aOblique](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/20161009aoblique/catalog.json) | 2016-10-09 | 1,381 | 20.6 GB | jpeg | 1,381 | n/a | none |
| [20161010aOblique](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/20161010aoblique/catalog.json) | 2016-10-10 | 727 | 11.7 GB | jpeg | 727 | n/a | none |
| [20161011_RGB_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/20161011-rgb-jpegtiles-gcs-nad83/catalog.json) | 2016-10-11 | 474 | 23.7 GB | jpeg | 474 | 23 cm | EPSG:4269 |
| [20161013_RGB_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/20161013-rgb-jpegtiles-gcs-nad83/catalog.json) | 2016-10-13 | 161 | 4.8 GB | jpeg | 161 | 27 cm | EPSG:4269 |
| [20161014_RGB_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/20161014-rgb-jpegtiles-gcs-nad83/catalog.json) | 2016-10-14 | 82 | 2.5 GB | jpeg | 82 | 27 cm | EPSG:4269 |
| [20161015_RGB_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/20161015-rgb-jpegtiles-gcs-nad83/catalog.json) | 2016-10-15 | 250 | 7.9 GB | jpeg | 250 | 27 cm | EPSG:4269 |
| [20161016_RGB_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/20161016-rgb-jpegtiles-gcs-nad83/catalog.json) | 2016-10-16 | 78 | 2.7 GB | jpeg | 78 | 27 cm | EPSG:4269 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-80.5138, 25.0084))
ORDER BY datetime DESC;
```

```sql
-- claim check: 6,222 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/items.parquet')
HAVING count(*) <> 6222 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 6,222 tiles use lossy JPEG compression inside the GeoTIFF.
- 6,222 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 5,177 tiles are oblique photos with no geotransform (`eri:georeferencing` = none). Their footprints are NOAA's approximate bounding boxes; they are not map-projected, and the overview leaves them out.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2016_Hurricane_Matthew/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/matthew/index.html>.
How this index is built: [provenance](../../README.md#provenance).
