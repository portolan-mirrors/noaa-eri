# 2025 Texas Flood: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after the 2025 Texas Flood to support emergency response.

This collection holds 5,768 tiles (1.76 TB) from 14 flights on
10 days from 2025-07-10 to 2025-07-22, within longitude -100.575 to -96.912
and latitude 29.375 to 31.600. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20250710a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/20250710a-rgb/catalog.json) | 2025-07-10 | 286 | 87.7 GB | lzw | 286 | 14 cm | EPSG:4326 |
| [20250711a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/20250711a-rgb/catalog.json) | 2025-07-11 | 236 | 65.8 GB | lzw | 236 | 14 cm | EPSG:4326 |
| [20250711b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/20250711b-rgb/catalog.json) | 2025-07-11 | 176 | 49.2 GB | lzw | 176 | 14 cm | EPSG:4326 |
| [20250712a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/20250712a-rgb/catalog.json) | 2025-07-12 | 163 | 48.7 GB | lzw | 163 | 14 cm | EPSG:4326 |
| [20250712b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/20250712b-rgb/catalog.json) | 2025-07-12 | 494 | 164.6 GB | lzw | 494 | 14 cm | EPSG:4326 |
| [20250714a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/20250714a-rgb/catalog.json) | 2025-07-14 | 221 | 58.8 GB | lzw | 221 | 14 cm | EPSG:4326 |
| [20250716a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/20250716a-rgb/catalog.json) | 2025-07-16 | 255 | 67.8 GB | lzw | 255 | 14 cm | EPSG:4326 |
| [20250717a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/20250717a-rgb/catalog.json) | 2025-07-17 | 1,319 | 443.2 GB | lzw | 1,319 | 14 cm | EPSG:4326 |
| [20250719a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/20250719a-rgb/catalog.json) | 2025-07-19 | 761 | 207.9 GB | lzw | 761 | 14 cm | EPSG:4326 |
| [20250719b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/20250719b-rgb/catalog.json) | 2025-07-19 | 342 | 112.3 GB | lzw | 342 | 14 cm | EPSG:4326 |
| [20250720a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/20250720a-rgb/catalog.json) | 2025-07-20 | 258 | 78.1 GB | lzw | 258 | 14 cm | EPSG:4326 |
| [20250721a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/20250721a-rgb/catalog.json) | 2025-07-21 | 658 | 187.8 GB | lzw | 658 | 14 cm | EPSG:4326 |
| [20250721b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/20250721b-rgb/catalog.json) | 2025-07-21 | 264 | 82.5 GB | lzw | 264 | 14 cm | EPSG:4326 |
| [20250722a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/20250722a-rgb/catalog.json) | 2025-07-22 | 335 | 109.5 GB | lzw | 335 | 14 cm | EPSG:4326 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-98.1562, 30.8312))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 5,768 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/items.parquet') HAVING count(*) <> 5768;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/items.parquet')
WHERE NOT "eri:cog";
```

## Known limitations

- NOAA's viewer page states: "The data provided on this site is for informational and planning purposes only. Absolutely no accuracy or completeness guarantee is implied or intended."
- The catalog-wide quirks (footprints are tile extents, flights overlap, CRSs differ between events)
  are in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License

U.S. federal government work, in the public domain in the United States. NOAA's terms on the [Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/) say the data "are open to the public and can be used as desired". NOAA requests attribution for unaltered data and asks that no one state or imply NOAA endorsement, or present modified data as original NOAA data. The STAC `license` field is `other`, with links to those terms.

## Source and provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division ([program page](https://www.ngs.noaa.gov/RSD/erp.shtml)).
The tiles are under `s3://noaa-eri-pds/2025_Texas_Flood/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/2025_eri/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
