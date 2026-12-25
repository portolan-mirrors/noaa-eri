# 2025 Midwest Flood: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after the 2025 Midwest Flood to support emergency response.

This collection holds 4,083 tiles (697.0 GB) from 6 flights on
3 days from 2025-04-10 to 2025-04-13, within longitude -87.650 to -84.525
and latitude 36.600 to 38.388. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20250410a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/20250410a-rgb/catalog.json) | 2025-04-10 | 267 | 73.9 GB | lzw | 267 | 14 cm | EPSG:4326 |
| [20250412a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/20250412a-rgb/catalog.json) | 2025-04-12 | 1,528 | 174.9 GB | lzw | 1,528 | 22 cm | EPSG:4326 |
| [20250412b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/20250412b-rgb/catalog.json) | 2025-04-12 | 239 | 73.9 GB | lzw | 239 | 13 cm | EPSG:4326 |
| [20250412c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/20250412c-rgb/catalog.json) | 2025-04-12 | 736 | 231.0 GB | lzw | 736 | 13 cm | EPSG:4326 |
| [20250412d_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/20250412d-rgb/catalog.json) | 2025-04-12 | 584 | 63.6 GB | lzw | 584 | 22 cm | EPSG:4326 |
| [20250413a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/20250413a-rgb/catalog.json) | 2025-04-13 | 729 | 79.6 GB | lzw | 729 | 22 cm | EPSG:4326 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-85.6937, 37.0187))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 4,083 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/items.parquet') HAVING count(*) <> 4083;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/items.parquet')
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
The tiles are under `s3://noaa-eri-pds/2025_Midwest_Flood/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/2025_eri/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
