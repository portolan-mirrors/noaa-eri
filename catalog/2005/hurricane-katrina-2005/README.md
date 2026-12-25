# Hurricane Katrina (2005): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Katrina (2005) to support emergency response.

This collection holds 1,990 tiles (13.8 GB) from 9 flights on
9 days from 2005-08-30 to 2005-09-08, within longitude -90.525 to -87.700
and latitude 28.950 to 30.825. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Louisiana (United States of America) 1,113; Mississippi (United States of America) 474; Alabama (United States of America) 179; off the 1:10m coastline 224.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [aug30JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/aug30jpegtiles-gcs-nad83/catalog.json) | 2005-08-30 | 116 | 831 MB | jpeg | 116 | 52 cm | EPSG:4269 |
| [aug31JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/aug31jpegtiles-gcs-nad83/catalog.json) | 2005-08-31 | 291 | 2.1 GB | jpeg | 291 | 52 cm | EPSG:4269 |
| [sep01JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/sep01jpegtiles-gcs-nad83/catalog.json) | 2005-09-01 | 387 | 1.5 GB | jpeg | 387 | 52 cm | EPSG:4269 |
| [sep02JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/sep02jpegtiles-gcs-nad83/catalog.json) | 2005-09-02 | 282 | 2.0 GB | jpeg | 282 | 52 cm | EPSG:4269 |
| [sep03JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/sep03jpegtiles-gcs-nad83/catalog.json) | 2005-09-03 | 341 | 2.2 GB | jpeg | 341 | 52 cm | EPSG:4269 |
| [sep04JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/sep04jpegtiles-gcs-nad83/catalog.json) | 2005-09-04 | 252 | 2.0 GB | jpeg | 252 | 52 cm | EPSG:4269 |
| [sep05JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/sep05jpegtiles-gcs-nad83/catalog.json) | 2005-09-05 | 65 | 378 MB | jpeg | 65 | 52 cm | EPSG:4269 |
| [sep07JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/sep07jpegtiles-gcs-nad83/catalog.json) | 2005-09-07 | 147 | 1.6 GB | jpeg | 147 | 52 cm | EPSG:4269 |
| [sep08JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/sep08jpegtiles-gcs-nad83/catalog.json) | 2005-09-08 | 109 | 1.3 GB | jpeg | 109 | 52 cm | EPSG:4269 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-88.4375, 30.3125))
ORDER BY datetime DESC;
```

```sql
-- claim check: 1,990 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/items.parquet')
HAVING count(*) <> 1990 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 1,990 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,990 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2005_Hurricane_Katrina/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/katrina/index.html>.
How this index is built: [provenance](../../README.md#provenance).
