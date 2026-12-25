# Hurricane Florence (2018): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Florence (2018) to support emergency response. NOAA's viewer page for the event says: "This imagery was acquired by the NOAA Remote Sensing Division to support NOAA homeland security and emergency response requirements."

This collection holds 2,663 tiles (129.4 GB) from 15 flights on
8 days from 2018-09-15 to 2018-09-22, within longitude -80.000 to -75.450
and latitude 32.625 to 36.950. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20180915a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/20180915a-rgb/catalog.json) | 2018-09-15 | 143 | 5.0 GB | jpeg | 143 | 14 cm | EPSG:4326 |
| [20180916a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/20180916a-rgb/catalog.json) | 2018-09-16 | 272 | 10.9 GB | jpeg | 272 | 14 cm | EPSG:4326 |
| [20180916b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/20180916b-rgb/catalog.json) | 2018-09-16 | 25 | 538 MB | jpeg | 25 | 14 cm | EPSG:4326 |
| [20180917a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/20180917a-rgb/catalog.json) | 2018-09-17 | 329 | 10.8 GB | jpeg | 329 | 14 cm | EPSG:4326 |
| [20180918a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/20180918a-rgb/catalog.json) | 2018-09-18 | 238 | 18.2 GB | jpeg | 238 | 14 cm | EPSG:4326 |
| [20180919a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/20180919a-rgb/catalog.json) | 2018-09-19 | 413 | 11.7 GB | jpeg | 413 | 27 cm | EPSG:4326 |
| [20180919b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/20180919b-rgb/catalog.json) | 2018-09-19 | 274 | 5.0 GB | jpeg | 274 | 27 cm | EPSG:4326 |
| [20180919c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/20180919c-rgb/catalog.json) | 2018-09-19 | 135 | 12.9 GB | jpeg | 135 | 14 cm | EPSG:4326 |
| [20180920a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/20180920a-rgb/catalog.json) | 2018-09-20 | 191 | 12.0 GB | jpeg | 191 | 14 cm | EPSG:4326 |
| [20180920b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/20180920b-rgb/catalog.json) | 2018-09-20 | 154 | 11.2 GB | jpeg | 154 | 14 cm | EPSG:4326 |
| [20180920c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/20180920c-rgb/catalog.json) | 2018-09-20 | 224 | 15.1 GB | jpeg | 224 | 14 cm | EPSG:4326 |
| [20180921a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/20180921a-rgb/catalog.json) | 2018-09-21 | 60 | 2.5 GB | jpeg | 60 | 14 cm | EPSG:4326 |
| [20180921b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/20180921b-rgb/catalog.json) | 2018-09-21 | 72 | 3.1 GB | jpeg | 72 | 14 cm | EPSG:4326 |
| [20180922a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/20180922a-rgb/catalog.json) | 2018-09-22 | 90 | 7.5 GB | jpeg | 90 | 14 cm | EPSG:4326 |
| [20180922b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/20180922b-rgb/catalog.json) | 2018-09-22 | 43 | 3.1 GB | jpeg | 43 | 14 cm | EPSG:4326 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-75.4875, 35.7125))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 2,663 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/items.parquet') HAVING count(*) <> 2663;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/items.parquet')
WHERE NOT "eri:cog";
```

## Known limitations

- 2,663 tiles use lossy JPEG compression inside the GeoTIFF.
- 2,663 tiles declare nodata 0. GDAL masks them by that value and ignores any alpha band, so true black pixels inside the image read as nodata too.
- NOAA's viewer page states: "The data provided on this site is for informational and planning purposes only. Absolutely no accuracy or completeness guarantee is implied or intended."
- The catalog-wide quirks (footprints are tile extents, flights overlap, CRSs differ between events)
  are in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License

U.S. federal government work, in the public domain in the United States. NOAA's terms on the [Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/) say the data "are open to the public and can be used as desired". NOAA requests attribution for unaltered data and asks that no one state or imply NOAA endorsement, or present modified data as original NOAA data. The STAC `license` field is `other`, with links to those terms.

## Source and provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division ([program page](https://www.ngs.noaa.gov/RSD/erp.shtml)).
The tiles are under `s3://noaa-eri-pds/2018_Hurricane_Florence/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/florence/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
