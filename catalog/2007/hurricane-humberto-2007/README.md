# Hurricane Humberto (2007): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Humberto (2007) to support emergency response. NOAA's viewer page for the event says: "This imagery was acquired by the NOAA Remote Sensing Division to support NOAA national security and emergency response requirements."

This collection holds 1,584 tiles (5.7 GB) from 6 flights on
2 days from 2007-09-15 to 2007-09-16, within longitude -95.275 to -93.752
and latitude 29.426 to 30.173. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [HUMBERTO25850113_1_1](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/humberto25850113-1-1/catalog.json) | 2007-09-15 | 261 | 796 MB | jpeg | 261 | 50 cm | EPSG:26915 |
| [HUMBERTO25850113_1_2](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/humberto25850113-1-2/catalog.json) | 2007-09-15 | 299 | 1.1 GB | jpeg | 299 | 50 cm | EPSG:26915 |
| [HUMBERTO25850113_1_3](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/humberto25850113-1-3/catalog.json) | 2007-09-15 | 198 | 653 MB | jpeg | 198 | 50 cm | EPSG:26915 |
| [HUMBERTO25948782_2_1](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/humberto25948782-2-1/catalog.json) | 2007-09-16 | 291 | 979 MB | jpeg | 291 | 50 cm | EPSG:26915 |
| [HUMBERTO25948782_2_2](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/humberto25948782-2-2/catalog.json) | 2007-09-16 | 291 | 1.2 GB | jpeg | 291 | 50 cm | EPSG:26915 |
| [HUMBERTO25948782_2_3](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/humberto25948782-2-3/catalog.json) | 2007-09-16 | 244 | 1.0 GB | jpeg | 244 | 50 cm | EPSG:26915 |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-93.8781, 29.663))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 1,584 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/items.parquet') HAVING count(*) <> 1584;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/items.parquet')
WHERE NOT "eri:cog";
```

## Known limitations

- 1,584 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,584 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 1,584 tiles carry a geotransform in UTM metres but declare no CRS (`proj:code` null). The UTM zone that places each tile on NOAA's footprint is in `eri:crs_inferred` (EPSG:26915, NAD83). Assign it before use, e.g. `gdal_translate -a_srs EPSG:<code>`. The footprints come from NOAA's index.
- The catalog-wide quirks (footprints are tile extents, flights overlap, CRSs differ between events)
  are in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License

U.S. federal government work, in the public domain in the United States. NOAA's terms on the [Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/) say the data "are open to the public and can be used as desired". NOAA requests attribution for unaltered data and asks that no one state or imply NOAA endorsement, or present modified data as original NOAA data. The STAC `license` field is `other`, with links to those terms.

## Source and provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division ([program page](https://www.ngs.noaa.gov/RSD/erp.shtml)).
The tiles are under `s3://noaa-eri-pds/2007_Hurricane_Humberto/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/humberto/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
