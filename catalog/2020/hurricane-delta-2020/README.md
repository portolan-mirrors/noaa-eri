# Hurricane Delta (2020): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-delta-2020/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Delta (2020) to support emergency response.

This collection holds 1,233 tiles (35.0 GB) from 4 flights on
2 days from 2020-10-10 to 2020-10-11, within longitude -94.800 to -91.975
and latitude 29.300 to 30.375. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Louisiana (United States of America) 1,044; Texas (United States of America) 86; off the 1:10m coastline 103.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20201010a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-delta-2020/20201010a-rgb/catalog.json) | 2020-10-10 | 204 | 6.7 GB | jpeg | 204 | 19 cm | EPSG:4326 |
| [20201010b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-delta-2020/20201010b-rgb/catalog.json) | 2020-10-10 | 334 | 8.5 GB | jpeg | 334 | 19 cm | EPSG:4326 |
| [20201010c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-delta-2020/20201010c-rgb/catalog.json) | 2020-10-10 | 488 | 12.2 GB | jpeg | 488 | 19 cm | EPSG:4326 |
| [20201011a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-delta-2020/20201011a-rgb/catalog.json) | 2020-10-11 | 207 | 7.5 GB | jpeg | 207 | 14 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-delta-2020/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-delta-2020/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-93.0125, 30.1875))
ORDER BY datetime DESC;
```

```sql
-- claim check: 1,233 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-delta-2020/items.parquet')
HAVING count(*) <> 1233 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 1,233 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,233 tiles have 3 bands and an internal mask band, which GDAL applies when reading; other software may show the masked collar as black. In the 2020 tiles sampled, the mask band's own overview levels mark every pixel valid, so even GDAL shows the collar black in a reduced-resolution read; treat pure black as fill there.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2020_Hurricane_Delta/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/delta/index.html>.
How this index is built: [provenance](../../README.md#provenance).
