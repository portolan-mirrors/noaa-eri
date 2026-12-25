# Hurricane Isaac (2012): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Isaac (2012) to support emergency response.

This collection holds 1,606 tiles (20.5 GB) from 11 flights on
4 days from 2012-08-31 to 2012-09-03, within longitude -90.575 to -87.425
and latitude 28.900 to 30.475. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Louisiana (United States of America) 870; Mississippi (United States of America) 332; Alabama (United States of America) 92; Florida (United States of America) 4; off the 1:10m coastline 308.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [aug31aJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/aug31ajpegtiles-gcs-nad83/catalog.json) | 2012-08-31 | 208 | 2.6 GB | jpeg | 208 | 33 cm | EPSG:4269 |
| [aug31bJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/aug31bjpegtiles-gcs-nad83/catalog.json) | 2012-08-31 | 58 | 826 MB | jpeg | 58 | 33 cm | EPSG:4269 |
| [aug31cJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/aug31cjpegtiles-gcs-nad83/catalog.json) | 2012-08-31 | 147 | 2.2 GB | jpeg | 147 | 33 cm | EPSG:4269 |
| [aug31dJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/aug31djpegtiles-gcs-nad83/catalog.json) | 2012-08-31 | 105 | 1.4 GB | jpeg | 105 | 33 cm | EPSG:4269 |
| [sep01aJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/sep01ajpegtiles-gcs-nad83/catalog.json) | 2012-09-01 | 218 | 2.3 GB | jpeg | 218 | 33 cm | EPSG:4269 |
| [sep01bJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/sep01bjpegtiles-gcs-nad83/catalog.json) | 2012-09-01 | 270 | 2.7 GB | jpeg | 270 | 33 cm | EPSG:4269 |
| [sep01cJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/sep01cjpegtiles-gcs-nad83/catalog.json) | 2012-09-01 | 128 | 1.9 GB | jpeg | 128 | 33 cm | EPSG:4269 |
| [sep02aJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/sep02ajpegtiles-gcs-nad83/catalog.json) | 2012-09-02 | 190 | 2.4 GB | jpeg | 190 | 33 cm | EPSG:4269 |
| [sep02bJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/sep02bjpegtiles-gcs-nad83/catalog.json) | 2012-09-02 | 144 | 2.6 GB | jpeg | 144 | 33 cm | EPSG:4269 |
| [sep03aJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/sep03ajpegtiles-gcs-nad83/catalog.json) | 2012-09-03 | 33 | 404 MB | jpeg | 33 | 33 cm | EPSG:4269 |
| [sep03bJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/sep03bjpegtiles-gcs-nad83/catalog.json) | 2012-09-03 | 105 | 1.3 GB | jpeg | 105 | 33 cm | EPSG:4269 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-89.1375, 28.9625))
ORDER BY datetime DESC;
```

```sql
-- claim check: 1,606 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/items.parquet')
HAVING count(*) <> 1606 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 1,606 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,606 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2012_Hurricane_Isaac/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/isaac/index.html>.
How this index is built: [provenance](../../README.md#provenance).
