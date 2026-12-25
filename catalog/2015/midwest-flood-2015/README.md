# 2015 Midwest Flood: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after the 2015 Midwest Flood to support emergency response. NOAA's viewer page for the event says: "This imagery was acquired by the NOAA Remote Sensing Division to support NOAA national security and emergency response requirements."

This collection holds 4,923 tiles (26.1 GB) from 10 flights on
7 days from 2016-01-03 to 2016-01-18, within longitude -92.900 to -89.287
and latitude 30.175 to 41.325. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20160103aRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160103argb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-03 | 306 | 3.1 GB | jpeg | 306 | 45 cm | EPSG:4269 |
| [20160103bRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160103brgb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-03 | 25 | 221 MB | jpeg | 25 | 46 cm | EPSG:4269 |
| [20160104aRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160104argb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-04 | 129 | 1.2 GB | jpeg | 129 | 44 cm | EPSG:4269 |
| [20160104bRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160104brgb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-04 | 2,224 | 984 MB | jpeg | 2,224 | 50 cm | EPSG:4269 |
| [20160113aRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160113argb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-13 | 183 | 1.7 GB | jpeg | 183 | 46 cm | EPSG:4269 |
| [20160115aRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160115argb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-15 | 207 | 1.2 GB | jpeg | 207 | 46 cm | EPSG:4269 |
| [20160116aRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160116argb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-16 | 102 | 594 MB | jpeg | 102 | 46 cm | EPSG:4269 |
| [20160116bRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160116brgb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-16 | 1,004 | 9.1 GB | jpeg | 1,004 | 46 cm | EPSG:4269 |
| [20160117aRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160117argb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-17 | 417 | 4.1 GB | jpeg | 417 | 46 cm | EPSG:4269 |
| [20160118aRGB_NADIR_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/20160118argb-nadir-jpegtiles-gcs-nad83/catalog.json) | 2016-01-18 | 326 | 3.9 GB | jpeg | 326 | 46 cm | EPSG:4269 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-91.2625, 34.6875))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 4,923 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/items.parquet') HAVING count(*) <> 4923;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/items.parquet')
WHERE NOT "eri:cog";
```

## Known limitations

- 4,923 tiles use lossy JPEG compression inside the GeoTIFF.
- 4,923 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- NOAA's viewer page states: "The data provided on this site is for informational and planning purposes only. Absolutely no accuracy or completeness guarantee is implied or intended."
- The catalog-wide quirks (footprints are tile extents, flights overlap, CRSs differ between events)
  are in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License

U.S. federal government work, in the public domain in the United States. NOAA's terms on the [Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/) say the data "are open to the public and can be used as desired". NOAA requests attribution for unaltered data and asks that no one state or imply NOAA endorsement, or present modified data as original NOAA data. The STAC `license` field is `other`, with links to those terms.

## Source and provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division ([program page](https://www.ngs.noaa.gov/RSD/erp.shtml)).
The tiles are under `s3://noaa-eri-pds/2015_Midwest_Flood/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/dec2015_midwestflood/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
