# Hurricane Ian (2022): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Ian (2022) to support emergency response. NOAA's viewer page for the event says: "This imagery was acquired by the NOAA Remote Sensing Division to support NOAA homeland security and emergency response requirements."

This collection holds 13,737 tiles (1.16 TB) from 13 flights on
5 days from 2022-09-29 to 2022-10-03, within longitude -83.013 to -78.462
and latitude 24.500 to 33.963. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20220929a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20220929a-rgb/catalog.json) | 2022-09-29 | 452 | 21.9 GB | lzw | 452 | 28 cm | EPSG:4326 |
| [20220930a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20220930a-rgb/catalog.json) | 2022-09-30 | 485 | 36.0 GB | lzw | 485 | 24 cm | EPSG:4326 |
| [20220930b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20220930b-rgb/catalog.json) | 2022-09-30 | 1,818 | 173.0 GB | lzw | 1,818 | 24 cm | EPSG:4326 |
| [20220930c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20220930c-rgb/catalog.json) | 2022-09-30 | 726 | 56.7 GB | lzw | 726 | 24 cm | EPSG:4326 |
| [20220930d_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20220930d-rgb/catalog.json) | 2022-09-30 | 1,818 | 173.2 GB | lzw | 1,818 | 24 cm | EPSG:4326 |
| [20221001a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20221001a-rgb/catalog.json) | 2022-10-01 | 1,718 | 129.2 GB | lzw | 1,718 | 24 cm | EPSG:4326 |
| [20221001b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20221001b-rgb/catalog.json) | 2022-10-01 | 1,045 | 78.2 GB | lzw | 1,045 | 23 cm | EPSG:4326 |
| [20221001c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20221001c-rgb/catalog.json) | 2022-10-01 | 995 | 88.8 GB | lzw | 995 | 23 cm | EPSG:4326 |
| [20221002a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20221002a-rgb/catalog.json) | 2022-10-02 | 1,222 | 128.1 GB | lzw | 1,222 | 23 cm | EPSG:4326 |
| [20221002b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20221002b-rgb/catalog.json) | 2022-10-02 | 1,485 | 134.5 GB | lzw | 1,485 | 23 cm | EPSG:4326 |
| [20221002c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20221002c-rgb/catalog.json) | 2022-10-02 | 972 | 60.5 GB | lzw | 972 | 23 cm | EPSG:4326 |
| [20221002d_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20221002d-rgb/catalog.json) | 2022-10-02 | 832 | 68.3 GB | lzw | 832 | 23 cm | EPSG:4326 |
| [20221003a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/20221003a-rgb/catalog.json) | 2022-10-03 | 169 | 12.7 GB | lzw | 169 | 23 cm | EPSG:4326 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-81.7938, 26.6812))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 13,737 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/items.parquet') HAVING count(*) <> 13737;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/items.parquet')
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
The tiles are under `s3://noaa-eri-pds/2022_Hurricane_Ian/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/ian/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
