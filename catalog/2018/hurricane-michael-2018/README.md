# Hurricane Michael (2018): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Michael (2018) to support emergency response. NOAA's viewer page for the event says: "This imagery was acquired by the NOAA Remote Sensing Division to support NOAA homeland security and emergency response requirements."

This collection holds 2,685 tiles (67.0 GB) from 5 flights on
4 days from 2018-10-11 to 2018-10-14, within longitude -88.050 to -83.000
and latitude 29.075 to 31.225. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20181011a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/20181011a-rgb/catalog.json) | 2018-10-11 | 534 | 10.5 GB | jpeg | 534 | 28 cm | EPSG:4326 |
| [20181012a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/20181012a-rgb/catalog.json) | 2018-10-12 | 410 | 12.8 GB | jpeg | 410 | 28 cm | EPSG:4326 |
| [20181012b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/20181012b-rgb/catalog.json) | 2018-10-12 | 476 | 12.0 GB | jpeg | 476 | 28 cm | EPSG:4326 |
| [20181013a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/20181013a-rgb/catalog.json) | 2018-10-13 | 633 | 13.8 GB | jpeg | 633 | 28 cm | EPSG:4326 |
| [20181014a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/20181014a-rgb/catalog.json) | 2018-10-14 | 632 | 17.9 GB | jpeg | 632 | 28 cm | EPSG:4326 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-84.7125, 29.7125))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 2,685 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/items.parquet') HAVING count(*) <> 2685;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/items.parquet')
WHERE NOT "eri:cog";
```

## Known limitations

- 2,685 tiles use lossy JPEG compression inside the GeoTIFF.
- 2,685 tiles declare nodata 0. GDAL masks them by that value and ignores any alpha band, so true black pixels inside the image read as nodata too.
- NOAA's viewer page states: "The data provided on this site is for informational and planning purposes only. Absolutely no accuracy or completeness guarantee is implied or intended."
- The catalog-wide quirks (footprints are tile extents, flights overlap, CRSs differ between events)
  are in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License

U.S. federal government work, in the public domain in the United States. NOAA's terms on the [Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/) say the data "are open to the public and can be used as desired". NOAA requests attribution for unaltered data and asks that no one state or imply NOAA endorsement, or present modified data as original NOAA data. The STAC `license` field is `other`, with links to those terms.

## Source and provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division ([program page](https://www.ngs.noaa.gov/RSD/erp.shtml)).
The tiles are under `s3://noaa-eri-pds/2018_Hurricane_Michael/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/michael/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
