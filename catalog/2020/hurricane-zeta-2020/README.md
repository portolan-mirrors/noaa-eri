# Hurricane Zeta (2020): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-zeta-2020/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Zeta (2020) to support emergency response.

This collection holds 1,856 tiles (43.4 GB) from 5 flights on
2 days from 2020-10-29 to 2020-10-30, within longitude -91.025 to -87.325
and latitude 28.850 to 30.700. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Louisiana (United States of America) 789; Mississippi (United States of America) 425; Alabama (United States of America) 171; Florida (United States of America) 11; off the 1:10m coastline 460.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20201029a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-zeta-2020/20201029a-rgb/catalog.json) | 2020-10-29 | 361 | 8.4 GB | jpeg | 361 | 19 cm | EPSG:4326 |
| [20201029b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-zeta-2020/20201029b-rgb/catalog.json) | 2020-10-29 | 167 | 2.5 GB | jpeg | 167 | 19 cm | EPSG:4326 |
| [20201029c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-zeta-2020/20201029c-rgb/catalog.json) | 2020-10-29 | 903 | 23.3 GB | jpeg | 903 | 19 cm | EPSG:4326 |
| [20201030a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-zeta-2020/20201030a-rgb/catalog.json) | 2020-10-30 | 176 | 4.3 GB | jpeg | 176 | 19 cm | EPSG:4326 |
| [20201030b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-zeta-2020/20201030b-rgb/catalog.json) | 2020-10-30 | 249 | 4.9 GB | jpeg | 249 | 19 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-zeta-2020/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-zeta-2020/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-88.0625, 30.2375))
ORDER BY datetime DESC;
```

```sql
-- claim check: 1,856 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-zeta-2020/items.parquet')
HAVING count(*) <> 1856 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 1,856 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,856 tiles have 3 bands and an internal mask band, which GDAL applies when reading; other software may show the masked collar as black. In the 2020 tiles sampled, the mask band's own overview levels mark every pixel valid, so even GDAL shows the collar black in a reduced-resolution read; treat pure black as fill there.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2020_Hurricane_Zeta/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/zeta/index.html>.
How this index is built: [provenance](../../README.md#provenance).
