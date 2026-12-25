# Hurricane Arthur (2014): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Arthur (2014) to support emergency response.

This collection holds 1,177 tiles (18.3 GB) from 3 flights on
2 days from 2014-07-02 to 2014-07-04, within longitude -76.105 to -75.452
and latitude 35.180 to 36.940. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: North Carolina (United States of America) 926; Virginia (United States of America) 165; off the 1:10m coastline 86.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20140702aOblique](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/20140702aoblique/catalog.json) | 2014-07-02 | 754 | 12.5 GB | jpeg | 754 | n/a | none |
| [20140704aOblique](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/20140704aoblique/catalog.json) | 2014-07-04 | 182 | 2.9 GB | jpeg | 182 | n/a | none |
| [20140704bOblique](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/20140704boblique/catalog.json) | 2014-07-04 | 241 | 3.0 GB | jpeg | 241 | n/a | none |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/items.parquet>. Also `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-76.0498, 36.9359))
ORDER BY datetime DESC;
```

```sql
-- claim check: 1,177 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/items.parquet')
HAVING count(*) <> 1177 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 1,177 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,177 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data.
- 1,177 tiles are oblique photos with no geotransform (`eri:georeferencing` = none). Their footprints are NOAA's approximate bounding boxes; they are not map-projected. With no map-projected tile, the event has no overview; its thumbnail draws the footprints.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2014_Hurricane_Arthur/`. NOAA's viewer for this event: <https://geodesy.noaa.gov/storm_archive/storms/arthur/oblique/index.html>.
How this index is built: [provenance](../../README.md#provenance).
