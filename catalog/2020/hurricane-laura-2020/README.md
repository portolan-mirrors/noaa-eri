# Hurricane Laura (2020): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Laura (2020) to support emergency response.

This collection holds 2,362 tiles (61.5 GB) from 10 flights on
5 days from 2020-08-27 to 2020-08-31, within longitude -94.525 to -88.775
and latitude 28.900 to 30.425. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Louisiana (United States of America) 1,917; Texas (United States of America) 225; off the 1:10m coastline 220.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20200827a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/20200827a-rgb/catalog.json) | 2020-08-27 | 284 | 2.3 GB | jpeg | 284 | 28 cm | EPSG:4326 |
| [20200828a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/20200828a-rgb/catalog.json) | 2020-08-28 | 360 | 7.0 GB | jpeg | 360 | 14 cm | EPSG:4326 |
| [20200828c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/20200828c-rgb/catalog.json) | 2020-08-28 | 118 | 2.6 GB | jpeg | 118 | 14 cm | EPSG:4326 |
| [20200829a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/20200829a-rgb/catalog.json) | 2020-08-29 | 142 | 5.3 GB | jpeg | 142 | 14 cm | EPSG:4326 |
| [20200829b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/20200829b-rgb/catalog.json) | 2020-08-29 | 145 | 5.5 GB | jpeg | 145 | 14 cm | EPSG:4326 |
| [20200830a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/20200830a-rgb/catalog.json) | 2020-08-30 | 368 | 12.1 GB | jpeg | 368 | 14 cm | EPSG:4326 |
| [20200830b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/20200830b-rgb/catalog.json) | 2020-08-30 | 264 | 8.8 GB | jpeg | 264 | 14 cm | EPSG:4326 |
| [20200830c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/20200830c-rgb/catalog.json) | 2020-08-30 | 204 | 7.6 GB | jpeg | 204 | 14 cm | EPSG:4326 |
| [20200830d_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/20200830d-rgb/catalog.json) | 2020-08-30 | 417 | 8.4 GB | jpeg | 417 | 14 cm | EPSG:4326 |
| [20200831a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/20200831a-rgb/catalog.json) | 2020-08-31 | 60 | 1.9 GB | jpeg | 60 | 14 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-88.7875, 29.8875))
ORDER BY datetime DESC;
```

```sql
-- claim check: 2,362 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/items.parquet')
HAVING count(*) <> 2362 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 2,362 tiles use lossy JPEG compression inside the GeoTIFF.
- 2,362 tiles have 3 bands and an internal mask band, which GDAL applies when reading; other software may show the masked collar as black. In the 2020 tiles sampled, the mask band's own overview levels mark every pixel valid, so even GDAL shows the collar black in a reduced-resolution read; treat pure black as fill there.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2020_Hurricane_Laura/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/laura/index.html>.
How this index is built: [provenance](../../README.md#provenance).
