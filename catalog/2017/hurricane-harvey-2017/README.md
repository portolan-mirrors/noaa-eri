# Hurricane Harvey (2017): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Harvey (2017) to support emergency response.

This collection holds 3,729 tiles (73.2 GB) from 15 flights on
8 days from 2017-08-27 to 2017-09-03, within longitude -97.500 to -93.625
and latitude 26.000 to 30.600. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Texas (United States of America) 3,341; Louisiana (United States of America) 42; off the 1:10m coastline 346.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20170827_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170827-rgb/catalog.json) | 2017-08-27 | 129 | 1.3 GB | jpeg | 129 | 28 cm | EPSG:4326 |
| [20170828a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170828a-rgb/catalog.json) | 2017-08-28 | 101 | 875 MB | jpeg | 101 | 28 cm | EPSG:4326 |
| [20170828b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170828b-rgb/catalog.json) | 2017-08-28 | 96 | 744 MB | jpeg | 96 | 28 cm | EPSG:4326 |
| [20170829a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170829a-rgb/catalog.json) | 2017-08-29 | 139 | 2.6 GB | jpeg | 139 | 28 cm | EPSG:4326 |
| [20170829b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170829b-rgb/catalog.json) | 2017-08-29 | 129 | 2.4 GB | jpeg | 129 | 28 cm | EPSG:4326 |
| [20170830_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170830-rgb/catalog.json) | 2017-08-30 | 466 | 6.6 GB | jpeg | 466 | 28 cm | EPSG:4326 |
| [20170831a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170831a-rgb/catalog.json) | 2017-08-31 | 555 | 10.7 GB | jpeg | 555 | 28 cm | EPSG:4326 |
| [20170831b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170831b-rgb/catalog.json) | 2017-08-31 | 134 | 5.3 GB | jpeg | 134 | 28 cm | EPSG:4326 |
| [20170901a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170901a-rgb/catalog.json) | 2017-09-01 | 253 | 4.9 GB | jpeg | 253 | 28 cm | EPSG:4326 |
| [20170901b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170901b-rgb/catalog.json) | 2017-09-01 | 217 | 7.0 GB | jpeg | 217 | 28 cm | EPSG:4326 |
| [20170901c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170901c-rgb/catalog.json) | 2017-09-01 | 239 | 7.2 GB | jpeg | 239 | 28 cm | EPSG:4326 |
| [20170902a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170902a-rgb/catalog.json) | 2017-09-02 | 369 | 8.5 GB | jpeg | 369 | 28 cm | EPSG:4326 |
| [20170902b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170902b-rgb/catalog.json) | 2017-09-02 | 214 | 2.1 GB | jpeg | 214 | 28 cm | EPSG:4326 |
| [20170902c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170902c-rgb/catalog.json) | 2017-09-02 | 386 | 8.4 GB | jpeg | 386 | 28 cm | EPSG:4326 |
| [20170903a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170903a-rgb/catalog.json) | 2017-09-03 | 302 | 4.6 GB | jpeg | 302 | 28 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-97.1375, 26.0125))
ORDER BY datetime DESC;
```

```sql
-- claim check: 3,729 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/items.parquet')
HAVING count(*) <> 3729 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 3,729 tiles use lossy JPEG compression inside the GeoTIFF.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2017_Hurricane_Harvey/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/harvey/index.html>.
How this index is built: [provenance](../../README.md#provenance).
