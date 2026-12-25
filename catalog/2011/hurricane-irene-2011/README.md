# Hurricane Irene (2011): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Irene (2011) to support emergency response. NOAA's viewer page for the event says: "This imagery was acquired by the NOAA Remote Sensing Division to support NOAA national security and emergency response requirements."

This collection holds 415 tiles (4.4 GB) from 4 flights on
4 days from 2011-08-28 to 2011-08-31, within longitude -77.129 to -75.028
and latitude 34.556 to 38.827. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [aug28JPEGtiles_UTMZone18](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/aug28jpegtiles-utmzone18/catalog.json) | 2011-08-28 | 266 | 3.2 GB | jpeg | 266 | 35 cm | EPSG:26918 |
| [aug29JPEGtiles_UTMZone18](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/aug29jpegtiles-utmzone18/catalog.json) | 2011-08-29 | 99 | 805 MB | jpeg | 99 | 35 cm | EPSG:26918 |
| [aug30JPEGtiles_UTMZone18](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/aug30jpegtiles-utmzone18/catalog.json) | 2011-08-30 | 27 | 244 MB | jpeg | 27 | 35 cm | EPSG:26918 |
| [aug31JPEGtiles_UTMZone18](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/aug31jpegtiles-utmzone18/catalog.json) | 2011-08-31 | 23 | 187 MB | jpeg | 23 | 35 cm | EPSG:26918 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-77.1141, 34.6499))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 415 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/items.parquet') HAVING count(*) <> 415;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/items.parquet')
WHERE NOT "eri:cog";
```

## Known limitations

- 415 tiles use lossy JPEG compression inside the GeoTIFF.
- 415 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 415 tiles carry a geotransform in UTM metres but declare no CRS (`proj:code` null). The UTM zone that places each tile on NOAA's footprint is in `eri:crs_inferred` (EPSG:26918, NAD83). Assign it before use, e.g. `gdal_translate -a_srs EPSG:<code>`. The footprints come from NOAA's index.
- NOAA's viewer page states: "The data provided on this site is for informational and planning purposes only. Absolutely no accuracy or completeness guarantee is implied or intended."
- The catalog-wide quirks (footprints are tile extents, flights overlap, CRSs differ between events)
  are in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License

U.S. federal government work, in the public domain in the United States. NOAA's terms on the [Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/) say the data "are open to the public and can be used as desired". NOAA requests attribution for unaltered data and asks that no one state or imply NOAA endorsement, or present modified data as original NOAA data. The STAC `license` field is `other`, with links to those terms.

## Source and provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division ([program page](https://www.ngs.noaa.gov/RSD/erp.shtml)).
The tiles are under `s3://noaa-eri-pds/2011_Hurricane_Irene/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/irene/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
