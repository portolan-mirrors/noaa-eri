# Hurricane Gustav (2008): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Gustav (2008) to support emergency response. NOAA's viewer page for the event says: "This imagery was acquired by the NOAA Remote Sensing Division to support NOAA national security and emergency response requirements."

This collection holds 882 tiles (4.3 GB) from 6 flights on
3 days from 2008-09-03 to 2008-09-07, within longitude -90.868 to -88.004
and latitude 29.033 to 30.301. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [GUSTAVC24703808_1_1](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/gustavc24703808-1-1/catalog.json) | 2008-09-03 | 220 | 837 MB | jpeg | 220 | 35 cm | EPSG:26915 |
| [GUSTAVC24757795_2_1](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/gustavc24757795-2-1/catalog.json) | 2008-09-03 | 218 | 962 MB | jpeg | 218 | 35 cm | EPSG:26915 |
| [GUSTAVC24974234_3_1](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/gustavc24974234-3-1/catalog.json) | 2008-09-05 | 143 | 700 MB | jpeg | 143 | 35 cm | EPSG:26915 |
| [GUSTAVC24974234_3_2](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/gustavc24974234-3-2/catalog.json) | 2008-09-05 | 166 | 918 MB | jpeg | 166 | 35 cm | EPSG:26915 |
| [GUSTAVC25161006_5_1](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/gustavc25161006-5-1/catalog.json) | 2008-09-07 | 61 | 459 MB | jpeg | 61 | 35 cm | EPSG:26915 |
| [GUSTAVC25161006_5_2](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/gustavc25161006-5-2/catalog.json) | 2008-09-07 | 74 | 449 MB | jpeg | 74 | 35 cm | EPSG:26915 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-88.8729, 30.06))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 882 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/items.parquet') HAVING count(*) <> 882;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/items.parquet')
WHERE NOT "eri:cog";
```

## Known limitations

- 882 tiles use lossy JPEG compression inside the GeoTIFF.
- 882 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 882 tiles carry a geotransform in UTM metres but declare no CRS (`proj:code` null). The UTM zone that places each tile on NOAA's footprint is in `eri:crs_inferred` (EPSG:26915, NAD83). Assign it before use, e.g. `gdal_translate -a_srs EPSG:<code>`. The footprints come from NOAA's index.
- The catalog-wide quirks (footprints are tile extents, flights overlap, CRSs differ between events)
  are in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License

U.S. federal government work, in the public domain in the United States. NOAA's terms on the [Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/) say the data "are open to the public and can be used as desired". NOAA requests attribution for unaltered data and asks that no one state or imply NOAA endorsement, or present modified data as original NOAA data. The STAC `license` field is `other`, with links to those terms.

## Source and provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division ([program page](https://www.ngs.noaa.gov/RSD/erp.shtml)).
The tiles are under `s3://noaa-eri-pds/2008_Hurricane_Gustav/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/gustav/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
