# 2023 California: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey filed under the bucket folder `2023_California/`.

This collection holds 15,012 tiles (864.1 GB) from 10 flights on
8 days from 2023-01-23 to 2023-02-06, within longitude -124.775 to -117.075
and latitude 32.525 to 48.438. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20230123a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230123a-rgb/catalog.json) | 2023-01-23 | 1,213 | 89.4 GB | lzw | 1,213 | 27 cm | EPSG:4326 |
| [20230124a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230124a-rgb/catalog.json) | 2023-01-24 | 678 | 54.0 GB | lzw | 678 | 27 cm | EPSG:4326 |
| [20230124b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230124b-rgb/catalog.json) | 2023-01-24 | 1,386 | 74.9 GB | lzw | 1,386 | 27 cm | EPSG:4326 |
| [20230125a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230125a-rgb/catalog.json) | 2023-01-25 | 727 | 44.0 GB | lzw | 727 | 27 cm | EPSG:4326 |
| [20230125b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230125b-rgb/catalog.json) | 2023-01-25 | 680 | 38.9 GB | lzw | 680 | 27 cm | EPSG:4326 |
| [20230126a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230126a-rgb/catalog.json) | 2023-01-26 | 2,150 | 110.1 GB | lzw | 2,150 | 26 cm | EPSG:4326 |
| [20230127a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230127a-rgb/catalog.json) | 2023-01-27 | 2,172 | 119.0 GB | lzw | 2,172 | 27 cm | EPSG:4326 |
| [20230129a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230129a-rgb/catalog.json) | 2023-01-29 | 3,535 | 190.8 GB | lzw | 3,535 | 25 cm | EPSG:4326 |
| [20230204a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230204a-rgb/catalog.json) | 2023-02-04 | 2,021 | 117.9 GB | lzw | 2,021 | 27 cm | EPSG:4326 |
| [20230206a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/20230206a-rgb/catalog.json) | 2023-02-06 | 450 | 25.1 GB | lzw | 450 | 28 cm | EPSG:4326 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-122.4688, 38.4313))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 15,012 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/items.parquet') HAVING count(*) <> 15012;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/items.parquet')
WHERE NOT "eri:cog";
```

## Known limitations


- The catalog-wide quirks (footprints are tile extents, flights overlap, CRSs differ between events)
  are in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License

U.S. federal government work, in the public domain in the United States. NOAA's terms on the [Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/) say the data "are open to the public and can be used as desired". NOAA requests attribution for unaltered data and asks that no one state or imply NOAA endorsement, or present modified data as original NOAA data. The STAC `license` field is `other`, with links to those terms.

## Source and provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division ([program page](https://www.ngs.noaa.gov/RSD/erp.shtml)).
The tiles are under `s3://noaa-eri-pds/2023_California/`. NOAA's viewer index: <https://storms.ngs.noaa.gov/>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
