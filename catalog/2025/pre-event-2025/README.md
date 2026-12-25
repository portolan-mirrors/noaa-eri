# 2025 pre-event baseline imagery: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/pre-event-2025/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey filed under the bucket folder `2025_Pre_Event/`, which belongs to no single event. NOAA's tutorial for the bucket is titled "Using Emergency Response and Pre-Event Imagery" ([PDF](https://github.com/NOAA-Big-Data-Program/bdp-data-docs/blob/main/NGS/NOAA_ER_Pre_Event_Data.pdf)) but does not describe the folder.

This collection holds 18,737 tiles (927.6 GB) from 2 flights on
1 day from 2025-01-01 to 2025-01-01, within longitude -97.500 to -80.025
and latitude 24.500 to 32.075. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America and Mexico: Florida (United States of America) 5,667; Texas (United States of America) 2,105; Louisiana (United States of America) 2,059; Alabama (United States of America) 577; Georgia (United States of America) 443; Mississippi (United States of America) 408; Tamaulipas (Mexico) 10; off the 1:10m coastline 7,468.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [EC2501a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/pre-event-2025/ec2501a-ob-n-rgb/catalog.json) | 2025-01-01 | 4,303 | 215.8 GB | deflate | 4,303 | 28 cm | EPSG:4326 |
| [GC2501a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/pre-event-2025/gc2501a-ob-n-rgb/catalog.json) | 2025-01-01 | 14,434 | 711.8 GB | deflate | 14,434 | 28 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2025/pre-event-2025/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, with their URLs. Every tile carries the same placeholder date, so this lists candidates by flight and does not say which is newest:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/pre-event-2025/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-80.0312, 26.5312))
ORDER BY "eri:flight", id;
```

```sql
-- claim check: 18,737 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/pre-event-2025/items.parquet')
HAVING count(*) <> 18737 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- Every tile is dated January 1. That is NOAA's placeholder date for this baseline collection, not an acquisition date.
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2025_Pre_Event/`. NOAA's viewer index: <https://storms.ngs.noaa.gov/>.
How this index is built: [provenance](../../README.md#provenance).
