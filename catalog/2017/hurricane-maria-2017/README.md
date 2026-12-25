# Hurricane Maria (2017): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-maria-2017/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Maria (2017) to support emergency response.

This collection holds 590 tiles (36.9 GB) from 8 flights on
5 days from 2017-09-22 to 2017-09-26, within longitude -66.950 to -64.550
and latitude 17.650 to 18.500. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In Puerto Rico and the United States Virgin Islands: Puerto Rico (Puerto Rico) 384; Saint Croix (United States Virgin Islands) 101; Saint Thomas (United States Virgin Islands) 23; Saint John (United States Virgin Islands) 10; off the 1:10m coastline 72.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20170922a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-maria-2017/20170922a-rgb/catalog.json) | 2017-09-22 | 82 | 1.7 GB | jpeg | 82 | 15 cm | EPSG:4326 |
| [20170923a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-maria-2017/20170923a-rgb/catalog.json) | 2017-09-23 | 44 | 3.6 GB | jpeg | 44 | 15 cm | EPSG:4326 |
| [20170923b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-maria-2017/20170923b-rgb/catalog.json) | 2017-09-23 | 38 | 3.3 GB | jpeg | 38 | 15 cm | EPSG:4326 |
| [20170924a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-maria-2017/20170924a-rgb/catalog.json) | 2017-09-24 | 70 | 4.1 GB | jpeg | 70 | 15 cm | EPSG:4326 |
| [20170924b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-maria-2017/20170924b-rgb/catalog.json) | 2017-09-24 | 164 | 10.5 GB | jpeg | 164 | 15 cm | EPSG:4326 |
| [20170925a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-maria-2017/20170925a-rgb/catalog.json) | 2017-09-25 | 48 | 3.9 GB | jpeg | 48 | 15 cm | EPSG:4326 |
| [20170926a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-maria-2017/20170926a-rgb/catalog.json) | 2017-09-26 | 101 | 6.8 GB | jpeg | 101 | 15 cm | EPSG:4326 |
| [20170926b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-maria-2017/20170926b-rgb/catalog.json) | 2017-09-26 | 43 | 2.9 GB | jpeg | 43 | 15 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-maria-2017/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-maria-2017/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-64.5625, 17.7375))
ORDER BY datetime DESC;
```

```sql
-- claim check: 590 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-maria-2017/items.parquet')
HAVING count(*) <> 590 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 590 tiles use lossy JPEG compression inside the GeoTIFF.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2017_Hurricane_Maria/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/maria/index.html>.
How this index is built: [provenance](../../README.md#provenance).
