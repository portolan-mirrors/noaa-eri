# Hurricane Ida (2021): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Ida (2021) to support emergency response. NOAA's viewer page for the event says: "This imagery was acquired by the NOAA Remote Sensing Division to support NOAA homeland security and emergency response requirements."

This collection holds 3,953 tiles (703.2 GB) from 8 flights on
4 days from 2021-08-30 to 2021-09-02, within longitude -93.400 to -88.612
and latitude 29.012 to 30.500. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20210830a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/20210830a-rgb/catalog.json) | 2021-08-30 | 890 | 135.4 GB | lzw | 890 | 14 cm | EPSG:4326 |
| [20210830b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/20210830b-rgb/catalog.json) | 2021-08-30 | 220 | 22.1 GB | lzw | 220 | 14 cm | EPSG:4326 |
| [20210831a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/20210831a-rgb/catalog.json) | 2021-08-31 | 1,295 | 182.8 GB | lzw | 1,295 | 14 cm | EPSG:4326 |
| [20210831b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/20210831b-rgb/catalog.json) | 2021-08-31 | 140 | 18.5 GB | lzw | 140 | 14 cm | EPSG:4326 |
| [20210901a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/20210901a-rgb/catalog.json) | 2021-09-01 | 640 | 156.5 GB | lzw | 640 | 9 cm | EPSG:4326 |
| [20210901b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/20210901b-rgb/catalog.json) | 2021-09-01 | 289 | 56.2 GB | lzw | 289 | 9 cm | EPSG:4326 |
| [20210902a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/20210902a-rgb/catalog.json) | 2021-09-02 | 347 | 64.1 GB | lzw | 347 | 14 cm | EPSG:4326 |
| [20210902b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/20210902b-rgb/catalog.json) | 2021-09-02 | 132 | 67.4 GB | lzw | 132 | 9 cm | EPSG:4326 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-89.9813, 29.8563))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 3,953 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/items.parquet') HAVING count(*) <> 3953;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/items.parquet')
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
The tiles are under `s3://noaa-eri-pds/2021_Hurricane_Ida/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/ida/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
