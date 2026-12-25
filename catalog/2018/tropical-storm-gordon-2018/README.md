# Tropical Storm Gordon (2018): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/tropical-storm-gordon-2018/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Tropical Storm Gordon (2018) to support emergency response.

This collection holds 374 tiles (3.2 GB) from 2 flights on
2 days from 2018-09-06 to 2018-09-07, within longitude -89.450 to -85.500
and latitude 29.975 to 30.450. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Florida (United States of America) 127; Mississippi (United States of America) 94; Alabama (United States of America) 63; off the 1:10m coastline 90.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20180906a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/tropical-storm-gordon-2018/20180906a-rgb/catalog.json) | 2018-09-06 | 196 | 1.8 GB | jpeg | 196 | 28 cm | EPSG:4326 |
| [20180907a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/tropical-storm-gordon-2018/20180907a-rgb/catalog.json) | 2018-09-07 | 178 | 1.4 GB | jpeg | 178 | 28 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2018/tropical-storm-gordon-2018/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2018/tropical-storm-gordon-2018/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-85.5125, 29.9875))
ORDER BY datetime DESC;
```

```sql
-- claim check: 374 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2018/tropical-storm-gordon-2018/items.parquet')
HAVING count(*) <> 374 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 374 tiles use lossy JPEG compression inside the GeoTIFF.
- 374 tiles declare nodata 0. GDAL masks them by that value and ignores any alpha band, so true black pixels inside the image read as nodata too.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2018_Tropical_Storm_Gordon/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/gordon/index.html>.
How this index is built: [provenance](../../README.md#provenance).
