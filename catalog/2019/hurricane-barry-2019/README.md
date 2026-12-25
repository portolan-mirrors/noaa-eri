# Hurricane Barry (2019): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-barry-2019/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Barry (2019) to support emergency response.

This collection holds 671 tiles (8.3 GB) from 3 flights on
3 days from 2019-07-16 to 2019-07-19, within longitude -93.850 to -88.800
and latitude 28.875 to 30.275. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Louisiana (United States of America) 608; Texas (United States of America) 4; Mississippi (United States of America) 2; off the 1:10m coastline 57.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20190716a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-barry-2019/20190716a-rgb/catalog.json) | 2019-07-16 | 472 | 4.8 GB | jpeg | 472 | 28 cm | EPSG:4326 |
| [20190717a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-barry-2019/20190717a-rgb/catalog.json) | 2019-07-17 | 131 | 1.1 GB | jpeg | 131 | 28 cm | EPSG:4326 |
| [20190719a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-barry-2019/20190719a-rgb/catalog.json) | 2019-07-19 | 68 | 2.4 GB | jpeg | 68 | 14 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-barry-2019/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-barry-2019/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-90.6375, 29.1875))
ORDER BY datetime DESC;
```

```sql
-- claim check: 671 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-barry-2019/items.parquet')
HAVING count(*) <> 671 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 671 tiles use lossy JPEG compression inside the GeoTIFF.
- 671 tiles declare nodata 0. GDAL masks them by that value and ignores any alpha band, so true black pixels inside the image read as nodata too.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2019_Hurricane_Barry/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/barry/index.html>.
How this index is built: [provenance](../../README.md#provenance).
