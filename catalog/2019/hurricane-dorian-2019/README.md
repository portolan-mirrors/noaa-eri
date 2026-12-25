# Hurricane Dorian (2019): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Dorian (2019) to support emergency response.

This collection holds 3,754 tiles (85.3 GB) from 13 flights on
8 days from 2019-09-04 to 2019-09-20, within longitude -81.725 to -75.425
and latitude 25.275 to 37.000. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America and The Bahamas: Florida (United States of America) 962; South Carolina (United States of America) 613; North Carolina (United States of America) 415; Georgia (United States of America) 252; Central Abaco (The Bahamas) 75; Virginia (United States of America) 67; West Grand Bahama (The Bahamas) 55; North Abaco (The Bahamas) 54; East Grand Bahama (The Bahamas) 52; South Abaco (The Bahamas) 43; Moore's Island (The Bahamas) 8; City of Freeport (The Bahamas) 4; off the 1:10m coastline 1,154.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20190904a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190904a-rgb/catalog.json) | 2019-09-04 | 36 | 363 MB | jpeg | 36 | 28 cm | EPSG:4326 |
| [20190905a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190905a-rgb/catalog.json) | 2019-09-05 | 847 | 13.1 GB | jpeg | 847 | 28 cm | EPSG:4326 |
| [20190905b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190905b-rgb/catalog.json) | 2019-09-05 | 712 | 6.7 GB | jpeg | 712 | 28 cm | EPSG:4326 |
| [20190906a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190906a-rgb/catalog.json) | 2019-09-06 | 323 | 6.4 GB | jpeg | 323 | 28 cm | EPSG:4326 |
| [20190906b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190906b-rgb/catalog.json) | 2019-09-06 | 629 | 12.0 GB | jpeg | 629 | 28 cm | EPSG:4326 |
| [20190907a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190907a-rgb/catalog.json) | 2019-09-07 | 358 | 5.6 GB | jpeg | 358 | 27 cm | EPSG:4326 |
| [20190907b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190907b-rgb/catalog.json) | 2019-09-07 | 318 | 5.7 GB | jpeg | 318 | 27 cm | EPSG:4326 |
| [20190917a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190917a-rgb/catalog.json) | 2019-09-17 | 88 | 8.7 GB | jpeg | 88 | 14 cm | EPSG:4326 |
| [20190917b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190917b-rgb/catalog.json) | 2019-09-17 | 95 | 8.4 GB | jpeg | 95 | 14 cm | EPSG:4326 |
| [20190918a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190918a-rgb/catalog.json) | 2019-09-18 | 70 | 3.9 GB | jpeg | 70 | 14 cm | EPSG:4326 |
| [20190918b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190918b-rgb/catalog.json) | 2019-09-18 | 52 | 3.0 GB | jpeg | 52 | 14 cm | EPSG:4326 |
| [20190919a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190919a-rgb/catalog.json) | 2019-09-19 | 158 | 8.5 GB | jpeg | 158 | 14 cm | EPSG:4326 |
| [20190920a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/20190920a-rgb/catalog.json) | 2019-09-20 | 68 | 3.0 GB | jpeg | 68 | 14 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-80.1125, 25.7875))
ORDER BY datetime DESC;
```

```sql
-- claim check: 3,754 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/items.parquet')
HAVING count(*) <> 3754 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 3,754 tiles use lossy JPEG compression inside the GeoTIFF.
- 3,754 tiles declare nodata 0. GDAL masks them by that value and ignores any alpha band, so true black pixels inside the image read as nodata too.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2019_Hurricane_Dorian/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/dorian/index.html>.
How this index is built: [provenance](../../README.md#provenance).
