# Hurricane Arthur (2014): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Arthur (2014) to support emergency response.

This collection holds 1,177 tiles (18.3 GB) from 3 flights on
2 days from 2014-07-02 to 2014-07-04, within longitude -76.105 to -75.452
and latitude 35.180 to 36.940. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20140702aOblique](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/20140702aoblique/catalog.json) | 2014-07-02 | 754 | 12.5 GB | jpeg | 754 | n/a | none |
| [20140704aOblique](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/20140704aoblique/catalog.json) | 2014-07-04 | 182 | 2.9 GB | jpeg | 182 | n/a | none |
| [20140704bOblique](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/20140704boblique/catalog.json) | 2014-07-04 | 241 | 3.0 GB | jpeg | 241 | n/a | none |

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/items.parquet>
- `thumbnail.png`: the footprints of the tiles (NOAA's approximate boxes for oblique photos) over a basemap, framed 3:2.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-76.0498, 36.9359))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 1,177 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/items.parquet') HAVING count(*) <> 1177;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/items.parquet')
WHERE NOT "eri:cog";
```

## Known limitations

- 1,177 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,177 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data.
- 1,177 tiles are oblique photos with no geotransform (`eri:georeferencing` = none). Their footprints are NOAA's approximate bounding boxes; they are not map-projected. With no map-projected tile, the event has no overview; its thumbnail draws the footprints.
- NOAA's viewer page states: "The data provided on this site is for informational and planning purposes only. Absolutely no accuracy or completeness guarantee is implied or intended."
- The catalog-wide quirks (footprints are tile extents, flights overlap, CRSs differ between events)
  are in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License

U.S. federal government work, in the public domain in the United States. NOAA's terms on the [Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/) say the data "are open to the public and can be used as desired". NOAA requests attribution for unaltered data and asks that no one state or imply NOAA endorsement, or present modified data as original NOAA data. The STAC `license` field is `other`, with links to those terms.

## Source and provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division ([program page](https://www.ngs.noaa.gov/RSD/erp.shtml)).
The tiles are under `s3://noaa-eri-pds/2014_Hurricane_Arthur/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/arthur/oblique/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
