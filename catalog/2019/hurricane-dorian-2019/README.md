# Hurricane Dorian (2019): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Dorian (2019) to support emergency response. NOAA's viewer page for the event says: "This imagery was acquired by the NOAA Remote Sensing Division to support NOAA homeland security and emergency response requirements."

This collection holds 3,754 tiles (85.3 GB) from 13 flights on
8 days from 2019-09-04 to 2019-09-20, within longitude -81.725 to -75.425
and latitude 25.275 to 37.000. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20190904a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190904a-rgb/catalog.json) | 2019-09-04 | 36 | 363 MB | jpeg | 36 | 28 cm | EPSG:4326 |
| [20190905a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190905a-rgb/catalog.json) | 2019-09-05 | 847 | 13.1 GB | jpeg | 847 | 28 cm | EPSG:4326 |
| [20190905b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190905b-rgb/catalog.json) | 2019-09-05 | 712 | 6.7 GB | jpeg | 712 | 28 cm | EPSG:4326 |
| [20190906a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190906a-rgb/catalog.json) | 2019-09-06 | 323 | 6.4 GB | jpeg | 323 | 28 cm | EPSG:4326 |
| [20190906b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190906b-rgb/catalog.json) | 2019-09-06 | 629 | 12.0 GB | jpeg | 629 | 28 cm | EPSG:4326 |
| [20190907a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190907a-rgb/catalog.json) | 2019-09-07 | 358 | 5.6 GB | jpeg | 358 | 27 cm | EPSG:4326 |
| [20190907b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190907b-rgb/catalog.json) | 2019-09-07 | 318 | 5.7 GB | jpeg | 318 | 27 cm | EPSG:4326 |
| [20190917a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190917a-rgb/catalog.json) | 2019-09-17 | 88 | 8.7 GB | jpeg | 88 | 14 cm | EPSG:4326 |
| [20190917b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190917b-rgb/catalog.json) | 2019-09-17 | 95 | 8.4 GB | jpeg | 95 | 14 cm | EPSG:4326 |
| [20190918a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190918a-rgb/catalog.json) | 2019-09-18 | 70 | 3.9 GB | jpeg | 70 | 14 cm | EPSG:4326 |
| [20190918b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190918b-rgb/catalog.json) | 2019-09-18 | 52 | 3.0 GB | jpeg | 52 | 14 cm | EPSG:4326 |
| [20190919a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190919a-rgb/catalog.json) | 2019-09-19 | 158 | 8.5 GB | jpeg | 158 | 14 cm | EPSG:4326 |
| [20190920a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190920a-rgb/catalog.json) | 2019-09-20 | 68 | 3.0 GB | jpeg | 68 | 14 cm | EPSG:4326 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-80.1125, 25.7875))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 3,754 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/items.parquet') HAVING count(*) <> 3754;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/items.parquet')
WHERE NOT "eri:cog";
```

## Known limitations

- 3,754 tiles use lossy JPEG compression inside the GeoTIFF.
- 3,754 tiles declare nodata 0. GDAL masks them by that value and ignores any alpha band, so true black pixels inside the image read as nodata too.
- NOAA's viewer page states: "The data provided on this site is for informational and planning purposes only. Absolutely no accuracy or completeness guarantee is implied or intended."
- The catalog-wide quirks (footprints are tile extents, flights overlap, CRSs differ between events)
  are in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License

U.S. federal government work, in the public domain in the United States. NOAA's terms on the [Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/) say the data "are open to the public and can be used as desired". NOAA requests attribution for unaltered data and asks that no one state or imply NOAA endorsement, or present modified data as original NOAA data. The STAC `license` field is `other`, with links to those terms.

## Source and provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division ([program page](https://www.ngs.noaa.gov/RSD/erp.shtml)).
The tiles are under `s3://noaa-eri-pds/2019_Hurricane_Dorian/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/dorian/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
