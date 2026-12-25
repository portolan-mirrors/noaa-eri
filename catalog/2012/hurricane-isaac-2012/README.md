# Hurricane Isaac (2012): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Isaac (2012) to support emergency response. NOAA's viewer page for the event says: "This imagery was acquired by the NOAA Remote Sensing Division to support NOAA national security and emergency response requirements."

This collection holds 1,606 tiles (20.5 GB) from 11 flights on
4 days from 2012-08-31 to 2012-09-03, within longitude -90.575 to -87.425
and latitude 28.900 to 30.475. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [aug31aJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/aug31ajpegtiles-gcs-nad83/catalog.json) | 2012-08-31 | 208 | 2.6 GB | jpeg | 208 | 33 cm | EPSG:4269 |
| [aug31bJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/aug31bjpegtiles-gcs-nad83/catalog.json) | 2012-08-31 | 58 | 826 MB | jpeg | 58 | 33 cm | EPSG:4269 |
| [aug31cJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/aug31cjpegtiles-gcs-nad83/catalog.json) | 2012-08-31 | 147 | 2.2 GB | jpeg | 147 | 33 cm | EPSG:4269 |
| [aug31dJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/aug31djpegtiles-gcs-nad83/catalog.json) | 2012-08-31 | 105 | 1.4 GB | jpeg | 105 | 33 cm | EPSG:4269 |
| [sep01aJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/sep01ajpegtiles-gcs-nad83/catalog.json) | 2012-09-01 | 218 | 2.3 GB | jpeg | 218 | 33 cm | EPSG:4269 |
| [sep01bJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/sep01bjpegtiles-gcs-nad83/catalog.json) | 2012-09-01 | 270 | 2.7 GB | jpeg | 270 | 33 cm | EPSG:4269 |
| [sep01cJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/sep01cjpegtiles-gcs-nad83/catalog.json) | 2012-09-01 | 128 | 1.9 GB | jpeg | 128 | 33 cm | EPSG:4269 |
| [sep02aJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/sep02ajpegtiles-gcs-nad83/catalog.json) | 2012-09-02 | 190 | 2.4 GB | jpeg | 190 | 33 cm | EPSG:4269 |
| [sep02bJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/sep02bjpegtiles-gcs-nad83/catalog.json) | 2012-09-02 | 144 | 2.6 GB | jpeg | 144 | 33 cm | EPSG:4269 |
| [sep03aJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/sep03ajpegtiles-gcs-nad83/catalog.json) | 2012-09-03 | 33 | 404 MB | jpeg | 33 | 33 cm | EPSG:4269 |
| [sep03bJpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/sep03bjpegtiles-gcs-nad83/catalog.json) | 2012-09-03 | 105 | 1.3 GB | jpeg | 105 | 33 cm | EPSG:4269 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-89.1375, 28.9625))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 1,606 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/items.parquet') HAVING count(*) <> 1606;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/items.parquet')
WHERE NOT "eri:cog";
```

## Known limitations

- 1,606 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,606 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- NOAA's viewer page states: "The data provided on this site is for informational and planning purposes only. Absolutely no accuracy or completeness guarantee is implied or intended."
- The catalog-wide quirks (footprints are tile extents, flights overlap, CRSs differ between events)
  are in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License

U.S. federal government work, in the public domain in the United States. NOAA's terms on the [Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/) say the data "are open to the public and can be used as desired". NOAA requests attribution for unaltered data and asks that no one state or imply NOAA endorsement, or present modified data as original NOAA data. The STAC `license` field is `other`, with links to those terms.

## Source and provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division ([program page](https://www.ngs.noaa.gov/RSD/erp.shtml)).
The tiles are under `s3://noaa-eri-pds/2012_Hurricane_Isaac/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/isaac/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
