# 2026 Midwest Flood: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after the 2026 Midwest Flood to support emergency response. NOAA's viewer page for the event says: "This imagery was acquired on 29 January 2026 by the NOAA Remote Sensing Division to support NOAA homeland security and emergency response requirements."

This collection holds 5,520 tiles (462.5 GB) from 4 flights on
3 days from 2026-01-29 to 2026-02-01, within longitude -91.100 to -87.575
and latitude 33.312 to 35.463. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20260129a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/20260129a-rgb/catalog.json) | 2026-01-29 | 1,182 | 98.2 GB | lzw | 1,182 | 27 cm | EPSG:4326 |
| [20260129b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/20260129b-rgb/catalog.json) | 2026-01-29 | 509 | 40.5 GB | lzw | 509 | 27 cm | EPSG:4326 |
| [20260130a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/20260130a-rgb/catalog.json) | 2026-01-30 | 1,944 | 164.7 GB | lzw | 1,944 | 27 cm | EPSG:4326 |
| [20260201a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/20260201a-rgb/catalog.json) | 2026-02-01 | 1,885 | 159.1 GB | lzw | 1,885 | 27 cm | EPSG:4326 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-87.6063, 35.2687))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 5,520 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/items.parquet') HAVING count(*) <> 5520;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/items.parquet')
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
The tiles are under `s3://noaa-eri-pds/2026_Midwest_Flood/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/2026_eri/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
