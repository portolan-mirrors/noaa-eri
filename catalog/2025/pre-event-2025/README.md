# 2025 pre-event baseline imagery: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/pre-event-2025/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey filed under the bucket folder `2025_Pre_Event/`, which belongs to no single event. NOAA's tutorial for the bucket is titled "Using Emergency Response and Pre-Event Imagery" ([PDF](https://github.com/NOAA-Big-Data-Program/bdp-data-docs/blob/main/NGS/NOAA_ER_Pre_Event_Data.pdf)) but does not describe the folder.

This collection holds 18,737 tiles (927.6 GB) from 2 flights on
1 day from 2025-01-01 to 2025-01-01, within longitude -97.500 to -80.025
and latitude 24.500 to 32.075. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [EC2501a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/pre-event-2025/ec2501a-ob-n-rgb/catalog.json) | 2025-01-01 | 4,303 | 215.8 GB | deflate | 4,303 | 28 cm | EPSG:4326 |
| [GC2501a_OB_N_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/pre-event-2025/gc2501a-ob-n-rgb/catalog.json) | 2025-01-01 | 14,434 | 711.8 GB | deflate | 14,434 | 28 cm | EPSG:4326 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2025/pre-event-2025/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/pre-event-2025/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, with their URLs. Every tile carries the same placeholder date, so this lists candidates by flight and does not say which is newest:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/pre-event-2025/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-80.0312, 26.5312))
ORDER BY "eri:flight", id;
```

```sql
-- claim check: the index holds 18,737 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/pre-event-2025/items.parquet') HAVING count(*) <> 18737;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/pre-event-2025/items.parquet')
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
The tiles are under `s3://noaa-eri-pds/2025_Pre_Event/`. NOAA's viewer index: <https://storms.ngs.noaa.gov/>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
