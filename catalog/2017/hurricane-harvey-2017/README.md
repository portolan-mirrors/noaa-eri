# Hurricane Harvey (2017): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Harvey (2017) to support emergency response. NOAA's viewer page for the event says: "This imagery was acquired by the NOAA Remote Sensing Division to support NOAA homeland security and emergency response requirements."

This collection holds 3,729 tiles (73.2 GB) from 15 flights on
8 days from 2017-08-27 to 2017-09-03, within longitude -97.500 to -93.625
and latitude 26.000 to 30.600. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20170827_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170827-rgb/catalog.json) | 2017-08-27 | 129 | 1.3 GB | jpeg | 129 | 28 cm | EPSG:4326 |
| [20170828a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170828a-rgb/catalog.json) | 2017-08-28 | 101 | 875 MB | jpeg | 101 | 28 cm | EPSG:4326 |
| [20170828b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170828b-rgb/catalog.json) | 2017-08-28 | 96 | 744 MB | jpeg | 96 | 28 cm | EPSG:4326 |
| [20170829a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170829a-rgb/catalog.json) | 2017-08-29 | 139 | 2.6 GB | jpeg | 139 | 28 cm | EPSG:4326 |
| [20170829b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170829b-rgb/catalog.json) | 2017-08-29 | 129 | 2.4 GB | jpeg | 129 | 28 cm | EPSG:4326 |
| [20170830_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170830-rgb/catalog.json) | 2017-08-30 | 466 | 6.6 GB | jpeg | 466 | 28 cm | EPSG:4326 |
| [20170831a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170831a-rgb/catalog.json) | 2017-08-31 | 555 | 10.7 GB | jpeg | 555 | 28 cm | EPSG:4326 |
| [20170831b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170831b-rgb/catalog.json) | 2017-08-31 | 134 | 5.3 GB | jpeg | 134 | 28 cm | EPSG:4326 |
| [20170901a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170901a-rgb/catalog.json) | 2017-09-01 | 253 | 4.9 GB | jpeg | 253 | 28 cm | EPSG:4326 |
| [20170901b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170901b-rgb/catalog.json) | 2017-09-01 | 217 | 7.0 GB | jpeg | 217 | 28 cm | EPSG:4326 |
| [20170901c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170901c-rgb/catalog.json) | 2017-09-01 | 239 | 7.2 GB | jpeg | 239 | 28 cm | EPSG:4326 |
| [20170902a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170902a-rgb/catalog.json) | 2017-09-02 | 369 | 8.5 GB | jpeg | 369 | 28 cm | EPSG:4326 |
| [20170902b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170902b-rgb/catalog.json) | 2017-09-02 | 214 | 2.1 GB | jpeg | 214 | 28 cm | EPSG:4326 |
| [20170902c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170902c-rgb/catalog.json) | 2017-09-02 | 386 | 8.4 GB | jpeg | 386 | 28 cm | EPSG:4326 |
| [20170903a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/20170903a-rgb/catalog.json) | 2017-09-03 | 302 | 4.6 GB | jpeg | 302 | 28 cm | EPSG:4326 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-97.1375, 26.0125))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 3,729 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/items.parquet') HAVING count(*) <> 3729;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/items.parquet')
WHERE NOT "eri:cog";
```

## Known limitations

- 3,729 tiles use lossy JPEG compression inside the GeoTIFF.
- NOAA's viewer page states: "The data provided on this site is for informational and planning purposes only. Absolutely no accuracy or completeness guarantee is implied or intended."
- The catalog-wide quirks (footprints are tile extents, flights overlap, CRSs differ between events)
  are in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License

U.S. federal government work, in the public domain in the United States. NOAA's terms on the [Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/) say the data "are open to the public and can be used as desired". NOAA requests attribution for unaltered data and asks that no one state or imply NOAA endorsement, or present modified data as original NOAA data. The STAC `license` field is `other`, with links to those terms.

## Source and provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division ([program page](https://www.ngs.noaa.gov/RSD/erp.shtml)).
The tiles are under `s3://noaa-eri-pds/2017_Hurricane_Harvey/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/harvey/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
