# 2024 pre-event baseline imagery: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/pre-event-2024/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey filed under the bucket folder `2024_Pre_Event/`, which belongs to no single event. NOAA's tutorial for the bucket is titled "Using Emergency Response and Pre-Event Imagery" ([PDF](https://github.com/NOAA-Big-Data-Program/bdp-data-docs/blob/main/NGS/NOAA_ER_Pre_Event_Data.pdf)) but does not describe the folder.

This collection holds 10,844 tiles (453.8 GB) from 2 flights on
2 days from 2024-03-19 to 2024-04-14, within longitude -82.950 to -64.700
and latitude 17.662 to 39.488. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America, Puerto Rico and the United States Virgin Islands: Florida (United States of America) 2,275; North Carolina (United States of America) 1,014; South Carolina (United States of America) 973; Puerto Rico (Puerto Rico) 705; Virginia (United States of America) 485; Georgia (United States of America) 447; New Jersey (United States of America) 297; Maryland (United States of America) 137; Delaware (United States of America) 128; Saint Croix (United States Virgin Islands) 4; off the 1:10m coastline 4,379.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [CB2401a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/pre-event-2024/cb2401a-ob-n-rgb/catalog.json) | 2024-03-19 | 1,020 | 39.9 GB | deflate | 1,020 | 29 cm | EPSG:4326 |
| [EC2401a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/pre-event-2024/ec2401a-ob-n-rgb/catalog.json) | 2024-04-14 | 9,824 | 413.9 GB | deflate | 9,824 | 28 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2024/pre-event-2024/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/pre-event-2024/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-64.7062, 17.6812))
ORDER BY datetime DESC;
```

```sql
-- claim check: 10,844 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/pre-event-2024/items.parquet')
HAVING count(*) <> 10844 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations


- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2024_Pre_Event/`. NOAA's viewer index: <https://storms.ngs.noaa.gov/>.
How this index is built: [provenance](../../README.md#provenance).
