# Hurricane Henri (2021): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-henri-2021/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Henri (2021) to support emergency response.

This collection holds 1,194 tiles (149.6 GB) from 4 flights on
2 days from 2021-08-23 to 2021-08-24, within longitude -72.175 to -69.912
and latitude 40.912 to 41.675. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Massachusetts (United States of America) 499; Rhode Island (United States of America) 120; New York (United States of America) 77; Connecticut (United States of America) 17; off the 1:10m coastline 481.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20210823a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-henri-2021/20210823a-rgb/catalog.json) | 2021-08-23 | 450 | 58.4 GB | lzw | 450 | 13 cm | EPSG:4326 |
| [20210823b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-henri-2021/20210823b-rgb/catalog.json) | 2021-08-23 | 10 | 807 MB | lzw | 10 | 13 cm | EPSG:4326 |
| [20210824a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-henri-2021/20210824a-rgb/catalog.json) | 2021-08-24 | 540 | 69.6 GB | lzw | 540 | 13 cm | EPSG:4326 |
| [20210824b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-henri-2021/20210824b-rgb/catalog.json) | 2021-08-24 | 194 | 20.8 GB | lzw | 194 | 13 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-henri-2021/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-henri-2021/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-69.9188, 41.2438))
ORDER BY datetime DESC;
```

```sql
-- claim check: 1,194 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-henri-2021/items.parquet')
HAVING count(*) <> 1194 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2021_Hurricane_Henri/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/henri/index.html>.
How this index is built: [provenance](../../README.md#provenance).
