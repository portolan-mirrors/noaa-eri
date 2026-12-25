# 2009 Nor'easter: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2009/noreaster-2009/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after the 2009 Nor'easter to support emergency response.

This collection holds 1,133 tiles (7.8 GB) from 4 flights on
2 days from 2009-11-15 to 2009-11-16, within longitude -76.376 to -75.029
and latitude 35.174 to 38.826. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Virginia (United States of America) 410; North Carolina (United States of America) 289; Maryland (United States of America) 82; Delaware (United States of America) 64; off the 1:10m coastline 288.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [Final_C1_images](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2009/noreaster-2009/final-c1-images/catalog.json) | 2009-11-15 | 277 | 2.2 GB | jpeg | 277 | 50 cm | EPSG:26918 |
| [Final_C2_images](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2009/noreaster-2009/final-c2-images/catalog.json) | 2009-11-15 | 277 | 1.4 GB | jpeg | 277 | 50 cm | EPSG:26918 |
| [nov15_images](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2009/noreaster-2009/nov15-images/catalog.json) | 2009-11-15 | 212 | 2.2 GB | jpeg | 212 | 50 cm | EPSG:26918 |
| [nov16_images](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2009/noreaster-2009/nov16-images/catalog.json) | 2009-11-16 | 367 | 2.0 GB | jpeg | 367 | 50 cm | EPSG:26918 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2009/noreaster-2009/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2009/noreaster-2009/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-76.3612, 36.9145))
ORDER BY datetime DESC;
```

```sql
-- claim check: 1,133 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2009/noreaster-2009/items.parquet')
HAVING count(*) <> 1133 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 1,133 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,133 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 1,133 tiles carry a geotransform in UTM metres but declare no CRS (`proj:code` null). The UTM zone that places each tile on NOAA's footprint is in `eri:crs_inferred` (EPSG:26918, NAD83). Assign it before use, e.g. `gdal_translate -a_srs EPSG:<code>`. The footprints come from NOAA's index.
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2009_NorEaster/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/nov09_ne/index.html>.
How this index is built: [provenance](../../README.md#provenance).
