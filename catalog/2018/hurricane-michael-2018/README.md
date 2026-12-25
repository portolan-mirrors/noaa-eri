# Hurricane Michael (2018): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Michael (2018) to support emergency response.

This collection holds 2,685 tiles (67.0 GB) from 5 flights on
4 days from 2018-10-11 to 2018-10-14, within longitude -88.050 to -83.000
and latitude 29.075 to 31.225. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Florida (United States of America) 2,333; Georgia (United States of America) 150; Alabama (United States of America) 31; off the 1:10m coastline 171.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20181011a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/20181011a-rgb/catalog.json) | 2018-10-11 | 534 | 10.5 GB | jpeg | 534 | 28 cm | EPSG:4326 |
| [20181012a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/20181012a-rgb/catalog.json) | 2018-10-12 | 410 | 12.8 GB | jpeg | 410 | 28 cm | EPSG:4326 |
| [20181012b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/20181012b-rgb/catalog.json) | 2018-10-12 | 476 | 12.0 GB | jpeg | 476 | 28 cm | EPSG:4326 |
| [20181013a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/20181013a-rgb/catalog.json) | 2018-10-13 | 633 | 13.8 GB | jpeg | 633 | 28 cm | EPSG:4326 |
| [20181014a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/20181014a-rgb/catalog.json) | 2018-10-14 | 632 | 17.9 GB | jpeg | 632 | 28 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-84.7125, 29.7125))
ORDER BY datetime DESC;
```

```sql
-- claim check: 2,685 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/items.parquet')
HAVING count(*) <> 2685 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 2,685 tiles use lossy JPEG compression inside the GeoTIFF.
- 2,685 tiles declare nodata 0. GDAL masks them by that value and ignores any alpha band, so true black pixels inside the image read as nodata too.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2018_Hurricane_Michael/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/michael/index.html>.
How this index is built: [provenance](../../README.md#provenance).
