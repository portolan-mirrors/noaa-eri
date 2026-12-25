# 2022 pre-event baseline imagery: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/pre-event-2022/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey filed under the bucket folder `2022_Pre_Event/`, which belongs to no single event. NOAA's tutorial for the bucket is titled "Using Emergency Response and Pre-Event Imagery" ([PDF](https://github.com/NOAA-Big-Data-Program/bdp-data-docs/blob/main/NGS/NOAA_ER_Pre_Event_Data.pdf)) but does not describe the folder.

This collection holds 24,566 tiles (714.8 GB) from 5 flights on
1 day from 2022-01-01 to 2022-01-01, within longitude -124.763 to -64.550
and latitude 17.662 to 48.413. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America, Puerto Rico, the United States Virgin Islands and British Virgin Islands: Florida (United States of America) 3,825; California (United States of America) 2,552; Texas (United States of America) 1,274; Massachusetts (United States of America) 1,123; Puerto Rico (Puerto Rico) 1,015; Washington (United States of America) 1,014; Louisiana (United States of America) 935; North Carolina (United States of America) 919; Oregon (United States of America) 822; South Carolina (United States of America) 552; New York (United States of America) 491; New Jersey (United States of America) 461; 14 more divisions 1,792; off the 1:10m coastline 7,791.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [CB2201a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/pre-event-2022/cb2201a-ob-n-rgb/catalog.json) | 2022-01-01 | 1,957 | 68.5 GB | deflate | 1,957 | 29 cm | EPSG:4326 |
| [EC2201a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/pre-event-2022/ec2201a-ob-n-rgb/catalog.json) | 2022-01-01 | 9,037 | 240.7 GB | deflate | 9,037 | 27 cm | EPSG:4326 |
| [GC2201a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/pre-event-2022/gc2201a-ob-n-rgb/catalog.json) | 2022-01-01 | 6,770 | 178.3 GB | deflate | 6,770 | 28 cm | EPSG:4326 |
| [GC2201b_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/pre-event-2022/gc2201b-ob-n-rgb/catalog.json) | 2022-01-01 | 548 | 13.0 GB | deflate | 548 | 28 cm | EPSG:4326 |
| [WC2201a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/pre-event-2022/wc2201a-ob-n-rgb/catalog.json) | 2022-01-01 | 6,254 | 214.4 GB | deflate | 6,254 | 27 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2022/pre-event-2022/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, with their URLs. Every tile carries the same placeholder date, so this lists candidates by flight and does not say which is newest:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2022/pre-event-2022/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-64.5563, 17.7437))
ORDER BY "eri:flight", id;
```

```sql
-- claim check: 24,566 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2022/pre-event-2022/items.parquet')
HAVING count(*) <> 24566 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- Every tile is dated January 1. That is NOAA's placeholder date for this baseline collection, not an acquisition date.
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2022_Pre_Event/`. NOAA's viewer index: <https://storms.ngs.noaa.gov/>.
How this index is built: [provenance](../../README.md#provenance).
