# Hurricane Katrina (2005): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Katrina (2005) to support emergency response. NOAA's viewer page for the event says: "This imagery was acquired by the NOAA Remote Sensing Division to support NOAA national security and emergency response requirements."

This collection holds 1,990 tiles (13.8 GB) from 9 flights on
9 days from 2005-08-30 to 2005-09-08, within longitude -90.525 to -87.700
and latitude 28.950 to 30.825. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [aug30JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/aug30jpegtiles-gcs-nad83/catalog.json) | 2005-08-30 | 116 | 831 MB | jpeg | 116 | 52 cm | EPSG:4269 |
| [aug31JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/aug31jpegtiles-gcs-nad83/catalog.json) | 2005-08-31 | 291 | 2.1 GB | jpeg | 291 | 52 cm | EPSG:4269 |
| [sep01JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/sep01jpegtiles-gcs-nad83/catalog.json) | 2005-09-01 | 387 | 1.5 GB | jpeg | 387 | 52 cm | EPSG:4269 |
| [sep02JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/sep02jpegtiles-gcs-nad83/catalog.json) | 2005-09-02 | 282 | 2.0 GB | jpeg | 282 | 52 cm | EPSG:4269 |
| [sep03JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/sep03jpegtiles-gcs-nad83/catalog.json) | 2005-09-03 | 341 | 2.2 GB | jpeg | 341 | 52 cm | EPSG:4269 |
| [sep04JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/sep04jpegtiles-gcs-nad83/catalog.json) | 2005-09-04 | 252 | 2.0 GB | jpeg | 252 | 52 cm | EPSG:4269 |
| [sep05JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/sep05jpegtiles-gcs-nad83/catalog.json) | 2005-09-05 | 65 | 378 MB | jpeg | 65 | 52 cm | EPSG:4269 |
| [sep07JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/sep07jpegtiles-gcs-nad83/catalog.json) | 2005-09-07 | 147 | 1.6 GB | jpeg | 147 | 52 cm | EPSG:4269 |
| [sep08JpegTiles_GCS_NAD83](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/sep08jpegtiles-gcs-nad83/catalog.json) | 2005-09-08 | 109 | 1.3 GB | jpeg | 109 | 52 cm | EPSG:4269 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-88.4375, 30.3125))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 1,990 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/items.parquet') HAVING count(*) <> 1990;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/items.parquet')
WHERE NOT "eri:cog";
```

## Known limitations

- 1,990 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,990 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- NOAA's viewer page states: "The data provided on this site is for informational and planning purposes only. Absolutely no accuracy or completeness guarantee is implied or intended."
- The catalog-wide quirks (footprints are tile extents, flights overlap, CRSs differ between events)
  are in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License

U.S. federal government work, in the public domain in the United States. NOAA's terms on the [Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/) say the data "are open to the public and can be used as desired". NOAA requests attribution for unaltered data and asks that no one state or imply NOAA endorsement, or present modified data as original NOAA data. The STAC `license` field is `other`, with links to those terms.

## Source and provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division ([program page](https://www.ngs.noaa.gov/RSD/erp.shtml)).
The tiles are under `s3://noaa-eri-pds/2005_Hurricane_Katrina/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/katrina/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
