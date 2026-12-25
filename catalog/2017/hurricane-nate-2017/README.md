# Hurricane Nate (2017): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-nate-2017/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Nate (2017) to support emergency response.

This collection holds 276 tiles (11.1 GB) from 1 flight on
1 day from 2017-10-10 to 2017-10-10, within longitude -90.075 to -87.650
and latitude 29.650 to 30.425. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Louisiana (United States of America) 86; Mississippi (United States of America) 74; Alabama (United States of America) 41; off the 1:10m coastline 75.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20171010a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-nate-2017/20171010a-rgb/catalog.json) | 2017-10-10 | 276 | 11.1 GB | jpeg | 276 | 14 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-nate-2017/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-nate-2017/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-87.6625, 30.2375))
ORDER BY datetime DESC;
```

```sql
-- claim check: 276 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-nate-2017/items.parquet')
HAVING count(*) <> 276 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 276 tiles use lossy JPEG compression inside the GeoTIFF.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2017_Hurricane_Nate/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/nate/index.html>.
How this index is built: [provenance](../../README.md#provenance).
