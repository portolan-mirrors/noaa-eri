# Hurricane Sally (2020): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Sally (2020) to support emergency response.

This collection holds 1,948 tiles (40.3 GB) from 8 flights on
4 days from 2020-09-18 to 2020-09-21, within longitude -88.100 to -85.450
and latitude 30.025 to 30.575. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Florida (United States of America) 1,416; Alabama (United States of America) 153; off the 1:10m coastline 379.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20200918a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/20200918a-rgb/catalog.json) | 2020-09-18 | 98 | 3.8 GB | jpeg | 98 | 14 cm | EPSG:4326 |
| [20200918b_NIR](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/20200918b-nir/catalog.json) | 2020-09-18 | 747 | 7.8 GB | jpeg | 747 | 14 cm | EPSG:4326 |
| [20200918c_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/20200918c-rgb/catalog.json) | 2020-09-18 | 85 | 1.7 GB | jpeg | 85 | 14 cm | EPSG:4326 |
| [20200918d_NIR](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/20200918d-nir/catalog.json) | 2020-09-18 | 341 | 2.5 GB | jpeg | 341 | 14 cm | EPSG:4326 |
| [20200919a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/20200919a-rgb/catalog.json) | 2020-09-19 | 196 | 5.8 GB | jpeg | 196 | 14 cm | EPSG:4326 |
| [20200920a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/20200920a-rgb/catalog.json) | 2020-09-20 | 57 | 1.3 GB | jpeg | 57 | 14 cm | EPSG:4326 |
| [20200920b_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/20200920b-rgb/catalog.json) | 2020-09-20 | 15 | 256 MB | jpeg | 15 | 14 cm | EPSG:4326 |
| [20200921a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/20200921a-rgb/catalog.json) | 2020-09-21 | 409 | 17.0 GB | jpeg | 409 | 14 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-86.3625, 30.3625))
ORDER BY datetime DESC;
```

```sql
-- claim check: 1,948 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/items.parquet')
HAVING count(*) <> 1948 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 1,948 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,088 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 860 tiles have 3 bands and an internal mask band, which GDAL applies when reading; other software may show the masked collar as black. In the 2020 tiles sampled, the mask band's own overview levels mark every pixel valid, so even GDAL shows the collar black in a reduced-resolution read; treat pure black as fill there.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2020_Hurricane_Sally/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/sally/index.html>.
How this index is built: [provenance](../../README.md#provenance).
