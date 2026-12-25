# 2023 pre-event baseline imagery: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/pre-event-2023/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey filed under the bucket folder `2023_Pre_Event/`, which belongs to no single event. NOAA's tutorial for the bucket is titled "Using Emergency Response and Pre-Event Imagery" ([PDF](https://github.com/NOAA-Big-Data-Program/bdp-data-docs/blob/main/NGS/NOAA_ER_Pre_Event_Data.pdf)) but does not describe the folder.

This collection holds 39,432 tiles (1.55 TB) from 6 flights on
1 day from 2023-01-01 to 2023-01-01, within longitude -124.775 to -74.112
and latitude 24.500 to 48.438. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America and Mexico: California (United States of America) 6,709; Florida (United States of America) 5,805; Texas (United States of America) 2,079; Louisiana (United States of America) 2,071; Oregon (United States of America) 1,284; North Carolina (United States of America) 1,224; Washington (United States of America) 1,190; South Carolina (United States of America) 967; Alabama (United States of America) 571; Mississippi (United States of America) 484; Georgia (United States of America) 448; Virginia (United States of America) 424; 9 more divisions 918; off the 1:10m coastline 15,258.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [EC2301a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/pre-event-2023/ec2301a-ob-n-rgb/catalog.json) | 2023-01-01 | 10,422 | 376.6 GB | deflate | 10,422 | 28 cm | EPSG:4326 |
| [GC2301a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/pre-event-2023/gc2301a-ob-n-rgb/catalog.json) | 2023-01-01 | 6,887 | 219.5 GB | deflate | 6,887 | 28 cm | EPSG:4326 |
| [GC2301b_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/pre-event-2023/gc2301b-ob-n-rgb/catalog.json) | 2023-01-01 | 7,380 | 288.3 GB | deflate | 7,380 | 28 cm | EPSG:4326 |
| [MW2301a_ND_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/pre-event-2023/mw2301a-nd-n-rgb/catalog.json) | 2023-01-01 | 246 | 15.3 GB | deflate | 246 | 20 cm | EPSG:4326 |
| [MW2301b_ND_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/pre-event-2023/mw2301b-nd-n-rgb/catalog.json) | 2023-01-01 | 125 | 7.3 GB | deflate | 125 | 20 cm | EPSG:4326 |
| [WC2301a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/pre-event-2023/wc2301a-ob-n-rgb/catalog.json) | 2023-01-01 | 14,372 | 638.2 GB | deflate | 14,372 | 27 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2023/pre-event-2023/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, with their URLs. Every tile carries the same placeholder date, so this lists candidates by flight and does not say which is newest:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2023/pre-event-2023/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-74.1188, 39.6937))
ORDER BY "eri:flight", id;
```

```sql
-- claim check: 39,432 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2023/pre-event-2023/items.parquet')
HAVING count(*) <> 39432 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- Every tile is dated January 1. That is NOAA's placeholder date for this baseline collection, not an acquisition date.
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2023_Pre_Event/`. NOAA's viewer index: <https://storms.ngs.noaa.gov/>.
How this index is built: [provenance](../../README.md#provenance).
