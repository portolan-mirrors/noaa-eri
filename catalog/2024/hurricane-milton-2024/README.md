# Hurricane Milton (2024): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Milton (2024) to support emergency response. NOAA's viewer page for the event says: "This imagery was acquired by the NOAA Remote Sensing Division to support NOAA homeland security and emergency response requirements."

This collection holds 5,954 tiles (960.6 GB) from 13 flights on
4 days from 2024-10-11 to 2024-10-14, within longitude -82.913 to -80.500
and latitude 26.062 to 29.688. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20241011a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/20241011a-rgb/catalog.json) | 2024-10-11 | 461 | 100.3 GB | lzw | 461 | 14 cm | EPSG:4326 |
| [20241011b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/20241011b-rgb/catalog.json) | 2024-10-11 | 469 | 107.5 GB | lzw | 469 | 14 cm | EPSG:4326 |
| [20241011c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/20241011c-rgb/catalog.json) | 2024-10-11 | 79 | 12.4 GB | lzw | 79 | 14 cm | EPSG:4326 |
| [20241011d_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/20241011d-rgb/catalog.json) | 2024-10-11 | 449 | 92.5 GB | lzw | 449 | 14 cm | EPSG:4326 |
| [20241012a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/20241012a-rgb/catalog.json) | 2024-10-12 | 978 | 67.3 GB | lzw | 978 | 28 cm | EPSG:4326 |
| [20241012b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/20241012b-rgb/catalog.json) | 2024-10-12 | 147 | 66.3 GB | lzw | 147 | 9 cm | EPSG:4326 |
| [20241012c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/20241012c-rgb/catalog.json) | 2024-10-12 | 262 | 69.9 GB | lzw | 262 | 14 cm | EPSG:4326 |
| [20241013a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/20241013a-rgb/catalog.json) | 2024-10-13 | 478 | 138.6 GB | lzw | 478 | 14 cm | EPSG:4326 |
| [20241013b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/20241013b-rgb/catalog.json) | 2024-10-13 | 131 | 34.1 GB | lzw | 131 | 14 cm | EPSG:4326 |
| [20241013c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/20241013c-rgb/catalog.json) | 2024-10-13 | 299 | 95.1 GB | lzw | 299 | 14 cm | EPSG:4326 |
| [20241013d_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/20241013d-rgb/catalog.json) | 2024-10-13 | 594 | 61.6 GB | lzw | 594 | 23 cm | EPSG:4326 |
| [20241014a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/20241014a-rgb/catalog.json) | 2024-10-14 | 810 | 57.0 GB | lzw | 810 | 28 cm | EPSG:4326 |
| [20241014b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/20241014b-rgb/catalog.json) | 2024-10-14 | 797 | 58.0 GB | lzw | 797 | 28 cm | EPSG:4326 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-82.4188, 27.2062))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 5,954 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/items.parquet') HAVING count(*) <> 5954;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/items.parquet')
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
The tiles are under `s3://noaa-eri-pds/2024_Hurricane_Milton/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/milton/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
