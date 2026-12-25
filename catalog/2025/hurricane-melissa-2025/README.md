# Hurricane Melissa (2025): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Melissa (2025) to support emergency response.

This collection holds 3,344 tiles (861.9 GB) from 12 flights on
7 days from 2025-10-31 to 2025-11-06, within longitude -78.388 to -76.387
and latitude 17.812 to 18.563. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In Jamaica: Saint Elizabeth (Jamaica) 639; Westmoreland (Jamaica) 545; Saint James (Jamaica) 378; Trelawny (Jamaica) 326; Saint Thomas (Jamaica) 216; Saint Ann (Jamaica) 212; Saint Andrew (Jamaica) 200; Manchester (Jamaica) 182; Saint Catherine (Jamaica) 159; Clarendon (Jamaica) 151; Portland (Jamaica) 105; Hanover (Jamaica) 63; 2 more divisions 33; off the 1:10m coastline 135.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20251031a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/20251031a-rgb/catalog.json) | 2025-10-31 | 366 | 92.9 GB | lzw | 366 | 15 cm | EPSG:4326 |
| [20251031b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/20251031b-rgb/catalog.json) | 2025-10-31 | 106 | 18.1 GB | lzw | 106 | 15 cm | EPSG:4326 |
| [20251101a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/20251101a-rgb/catalog.json) | 2025-11-01 | 408 | 119.0 GB | lzw | 408 | 15 cm | EPSG:4326 |
| [20251102a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/20251102a-rgb/catalog.json) | 2025-11-02 | 177 | 58.1 GB | lzw | 177 | 15 cm | EPSG:4326 |
| [20251102b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/20251102b-rgb/catalog.json) | 2025-11-02 | 248 | 56.1 GB | lzw | 248 | 15 cm | EPSG:4326 |
| [20251103a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/20251103a-rgb/catalog.json) | 2025-11-03 | 460 | 101.4 GB | lzw | 460 | 15 cm | EPSG:4326 |
| [20251104a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/20251104a-rgb/catalog.json) | 2025-11-04 | 520 | 157.8 GB | lzw | 520 | 15 cm | EPSG:4326 |
| [20251104b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/20251104b-rgb/catalog.json) | 2025-11-04 | 162 | 40.5 GB | lzw | 162 | 15 cm | EPSG:4326 |
| [20251105a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/20251105a-rgb/catalog.json) | 2025-11-05 | 219 | 49.2 GB | lzw | 219 | 15 cm | EPSG:4326 |
| [20251105b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/20251105b-rgb/catalog.json) | 2025-11-05 | 185 | 54.5 GB | lzw | 185 | 15 cm | EPSG:4326 |
| [20251106a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/20251106a-rgb/catalog.json) | 2025-11-06 | 231 | 57.4 GB | lzw | 231 | 15 cm | EPSG:4326 |
| [20251106b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/20251106b-rgb/catalog.json) | 2025-11-06 | 262 | 57.0 GB | lzw | 262 | 15 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-77.6937, 17.8563))
ORDER BY datetime DESC;
```

```sql
-- claim check: 3,344 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/items.parquet')
HAVING count(*) <> 3344 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2025_Hurricane_Melissa/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/melissa/index.html>.
How this index is built: [provenance](../../README.md#provenance).
