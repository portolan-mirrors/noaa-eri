# Hurricane Irene (2011): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Irene (2011) to support emergency response.

This collection holds 415 tiles (4.4 GB) from 4 flights on
4 days from 2011-08-28 to 2011-08-31, within longitude -77.129 to -75.028
and latitude 34.556 to 38.827. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: North Carolina (United States of America) 237; Virginia (United States of America) 47; Maryland (United States of America) 38; Delaware (United States of America) 36; off the 1:10m coastline 57.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [aug28JPEGtiles_UTMZone18](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/aug28jpegtiles-utmzone18/catalog.json) | 2011-08-28 | 266 | 3.2 GB | jpeg | 266 | 35 cm | EPSG:26918 |
| [aug29JPEGtiles_UTMZone18](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/aug29jpegtiles-utmzone18/catalog.json) | 2011-08-29 | 99 | 805 MB | jpeg | 99 | 35 cm | EPSG:26918 |
| [aug30JPEGtiles_UTMZone18](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/aug30jpegtiles-utmzone18/catalog.json) | 2011-08-30 | 27 | 244 MB | jpeg | 27 | 35 cm | EPSG:26918 |
| [aug31JPEGtiles_UTMZone18](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/aug31jpegtiles-utmzone18/catalog.json) | 2011-08-31 | 23 | 187 MB | jpeg | 23 | 35 cm | EPSG:26918 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-77.1141, 34.6499))
ORDER BY datetime DESC;
```

```sql
-- claim check: 415 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/items.parquet')
HAVING count(*) <> 415 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 415 tiles use lossy JPEG compression inside the GeoTIFF.
- 415 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 415 tiles carry a geotransform in UTM metres but declare no CRS (`proj:code` null). The UTM zone that places each tile on NOAA's footprint is in `eri:crs_inferred` (EPSG:26918, NAD83). Assign it before use, e.g. `gdal_translate -a_srs EPSG:<code>`. The footprints come from NOAA's index.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2011_Hurricane_Irene/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/irene/index.html>.
How this index is built: [provenance](../../README.md#provenance).
