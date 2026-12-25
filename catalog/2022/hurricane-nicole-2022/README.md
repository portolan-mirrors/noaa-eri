# Hurricane Nicole (2022): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-nicole-2022/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Nicole (2022) to support emergency response.

This collection holds 2,232 tiles (489.7 GB) from 4 flights on
4 days from 2022-11-12 to 2022-11-15, within longitude -81.375 to -80.012
and latitude 26.437 to 30.188. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Florida (United States of America) 1,983; off the 1:10m coastline 249.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20221112a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-nicole-2022/20221112a-rgb/catalog.json) | 2022-11-12 | 448 | 100.7 GB | lzw | 448 | 14 cm | EPSG:4326 |
| [20221113a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-nicole-2022/20221113a-rgb/catalog.json) | 2022-11-13 | 191 | 46.8 GB | lzw | 191 | 14 cm | EPSG:4326 |
| [20221114a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-nicole-2022/20221114a-rgb/catalog.json) | 2022-11-14 | 786 | 171.9 GB | lzw | 786 | 14 cm | EPSG:4326 |
| [20221115a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-nicole-2022/20221115a-rgb/catalog.json) | 2022-11-15 | 807 | 170.3 GB | lzw | 807 | 14 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-nicole-2022/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-nicole-2022/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-80.8063, 28.9062))
ORDER BY datetime DESC;
```

```sql
-- claim check: 2,232 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-nicole-2022/items.parquet')
HAVING count(*) <> 2232 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2022_Hurricane_Nicole/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/nicole/index.html>.
How this index is built: [provenance](../../README.md#provenance).
