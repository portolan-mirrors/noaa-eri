# 2026 pre-event baseline imagery: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey filed under the bucket folder `2026_Pre_Event/`, which belongs to no single event. NOAA's tutorial for the bucket is titled "Using Emergency Response and Pre-Event Imagery" ([PDF](https://github.com/NOAA-Big-Data-Program/bdp-data-docs/blob/main/NGS/NOAA_ER_Pre_Event_Data.pdf)) but does not describe the folder.

This collection holds 39,151 tiles (1.92 TB) from 7 flights on
1 day from 2026-01-01 to 2026-01-01, within longitude -124.775 to -73.262
and latitude 24.500 to 48.438. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [EC2601a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/ec2601a-ob-n-rgb/catalog.json) | 2026-01-01 | 8,890 | 438.2 GB | deflate | 8,890 | 28 cm | EPSG:4326 |
| [EC2601b_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/ec2601b-ob-n-rgb/catalog.json) | 2026-01-01 | 2,374 | 101.7 GB | deflate | 2,374 | 27 cm | EPSG:4326 |
| [GC2601a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/gc2601a-ob-n-rgb/catalog.json) | 2026-01-01 | 3,214 | 149.5 GB | deflate | 3,214 | 28 cm | EPSG:4326 |
| [GC2601b_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/gc2601b-ob-n-rgb/catalog.json) | 2026-01-01 | 2,029 | 90.0 GB | deflate | 2,029 | 28 cm | EPSG:4326 |
| [GC2601c_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/gc2601c-ob-n-rgb/catalog.json) | 2026-01-01 | 9,548 | 474.9 GB | deflate | 9,548 | 28 cm | EPSG:4326 |
| [WC2601a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/wc2601a-ob-n-rgb/catalog.json) | 2026-01-01 | 9,349 | 471.4 GB | deflate | 9,349 | 27 cm | EPSG:4326 |
| [WC2601b_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/wc2601b-ob-n-rgb/catalog.json) | 2026-01-01 | 3,747 | 191.1 GB | deflate | 3,747 | 25 cm | EPSG:4326 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, with their URLs. Every tile carries the same placeholder date, so this lists candidates by flight and does not say which is newest:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-75.4188, 35.6562))
ORDER BY "eri:flight", id;
```

```sql
-- claim check: the index holds 39,151 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/items.parquet') HAVING count(*) <> 39151;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/items.parquet')
WHERE NOT "eri:cog";
```

## Known limitations

- Every tile is dated January 1. That is NOAA's placeholder date for this baseline collection, not an acquisition date.
- The catalog-wide quirks (footprints are tile extents, flights overlap, CRSs differ between events)
  are in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License

U.S. federal government work, in the public domain in the United States. NOAA's terms on the [Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/) say the data "are open to the public and can be used as desired". NOAA requests attribution for unaltered data and asks that no one state or imply NOAA endorsement, or present modified data as original NOAA data. The STAC `license` field is `other`, with links to those terms.

## Source and provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division ([program page](https://www.ngs.noaa.gov/RSD/erp.shtml)).
The tiles are under `s3://noaa-eri-pds/2026_Pre_Event/`. NOAA's viewer index: <https://storms.ngs.noaa.gov/>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
