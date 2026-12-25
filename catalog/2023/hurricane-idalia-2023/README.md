# Hurricane Idalia (2023): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-idalia-2023/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Idalia (2023) to support emergency response.

This collection holds 3,876 tiles (689.8 GB) from 5 flights on
3 days from 2023-08-31 to 2023-09-02, within longitude -83.713 to -81.300
and latitude 26.400 to 31.238. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Florida (United States of America) 2,510; Georgia (United States of America) 125; off the 1:10m coastline 1,241.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20230831a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-idalia-2023/20230831a-rgb/catalog.json) | 2023-08-31 | 613 | 138.8 GB | lzw | 613 | 14 cm | EPSG:4326 |
| [20230831b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-idalia-2023/20230831b-rgb/catalog.json) | 2023-08-31 | 1,042 | 68.2 GB | lzw | 1,042 | 28 cm | EPSG:4326 |
| [20230901a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-idalia-2023/20230901a-rgb/catalog.json) | 2023-09-01 | 1,178 | 233.2 GB | lzw | 1,178 | 14 cm | EPSG:4326 |
| [20230901b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-idalia-2023/20230901b-rgb/catalog.json) | 2023-09-01 | 229 | 44.0 GB | lzw | 229 | 14 cm | EPSG:4326 |
| [20230902a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-idalia-2023/20230902a-rgb/catalog.json) | 2023-09-02 | 814 | 205.8 GB | lzw | 814 | 14 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-idalia-2023/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-idalia-2023/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-82.9062, 29.2188))
ORDER BY datetime DESC;
```

```sql
-- claim check: 3,876 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-idalia-2023/items.parquet')
HAVING count(*) <> 3876 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2023_Hurricane_Idalia/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/idalia/index.html>.
How this index is built: [provenance](../../README.md#provenance).
