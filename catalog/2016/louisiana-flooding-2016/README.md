# 2016 Louisiana Flooding: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after the 2016 Louisiana Flooding to support emergency response. NOAA's viewer page for the event says: "This imagery was acquired by the NOAA Remote Sensing Division to support NOAA national security and emergency response requirements."

This collection holds 2,644 tiles (41.7 GB) from 4 flights on
3 days from 2016-08-14 to 2016-08-18, within longitude -92.875 to -90.225
and latitude 29.650 to 30.975. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20160814a_JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/20160814a-jpegtiles-gcs-nad83/catalog.json) | 2016-08-14 | 444 | 7.2 GB | jpeg | 444 | 33 cm | EPSG:4269 |
| [20160815aJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/20160815ajpegtiles-gcs-nad83/catalog.json) | 2016-08-15 | 195 | 3.2 GB | jpeg | 195 | 33 cm | EPSG:4269 |
| [20160815obOblique](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/20160815oboblique/catalog.json) | 2016-08-15 | 1,801 | 26.0 GB | jpeg | 1,801 | n/a | none |
| [20160818aJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/20160818ajpegtiles-gcs-nad83/catalog.json) | 2016-08-18 | 204 | 5.3 GB | jpeg | 204 | 33 cm | EPSG:4269 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-91.8625, 30.2125))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 2,644 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/items.parquet') HAVING count(*) <> 2644;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/items.parquet')
WHERE NOT "eri:cog";
```

## Known limitations

- 2,644 tiles use lossy JPEG compression inside the GeoTIFF.
- 2,644 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 1,801 tiles are oblique photos with no geotransform (`eri:georeferencing` = none). Their footprints are NOAA's approximate bounding boxes; they are not map-projected, and the overview leaves them out.
- NOAA's viewer page states: "The data provided on this site is for informational and planning purposes only. Absolutely no accuracy or completeness guarantee is implied or intended."
- The catalog-wide quirks (footprints are tile extents, flights overlap, CRSs differ between events)
  are in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License

U.S. federal government work, in the public domain in the United States. NOAA's terms on the [Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/) say the data "are open to the public and can be used as desired". NOAA requests attribution for unaltered data and asks that no one state or imply NOAA endorsement, or present modified data as original NOAA data. The STAC `license` field is `other`, with links to those terms.

## Source and provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division ([program page](https://www.ngs.noaa.gov/RSD/erp.shtml)).
The tiles are under `s3://noaa-eri-pds/2016_Louisiana_Flooding/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/aug2016_lafloods/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
