# 2020 Nashville Tornado: NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/nashville-tornado-2020/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after the 2020 Nashville Tornado to support emergency response.

This collection holds 163 tiles (7.1 GB) from 1 flight on
1 day from 2020-03-07 to 2020-03-07, within longitude -87.025 to -85.425
and latitude 36.100 to 36.225. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

## Where

In the United States of America: Tennessee (United States of America) 163.

## Flights

| Flight | Dates | Tiles | Size | Compression | COG | Median GSD | CRS |
|---|---|---:|---:|---|---:|---:|---|
| [20200307a_RGB](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/nashville-tornado-2020/20200307a-rgb/catalog.json) | 2020-03-07 | 163 | 7.1 GB | jpeg | 163 | 14 cm | EPSG:4326 |

## Files

`items.parquet`, the stac-geoparquet item index: <https://data.source.coop/portolan-mirrors/noaa-eri/2020/nashville-tornado-2020/items.parquet>. Also `overview.tif` and `thumbnail.png` (described in collection.json), for browsing only.

## Quickstart

The tiles that cover one point, newest first, with their URLs:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2020/nashville-tornado-2020/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-85.4375, 36.1375))
ORDER BY datetime DESC;
```

```sql
-- claim check: 163 tiles, 0 of them not cloud-optimized
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2020/nashville-tornado-2020/items.parquet')
HAVING count(*) <> 163 OR count(*) FILTER (WHERE NOT "eri:cog") <> 0;
```

## Known limitations

- 163 tiles use lossy JPEG compression inside the GeoTIFF.
- 163 tiles have 3 bands and an internal mask band, which GDAL applies when reading; other software may show the masked collar as black. In the 2020 tiles sampled, the mask band's own overview levels mark every pixel valid, so even GDAL shows the collar black in a reduced-resolution read; treat pure black as fill there.
- NOAA's viewer page for this event carries NOAA's accuracy disclaimer, quoted in the [catalog README](../../README.md#use-cases-and-limits).
- Catalog-wide quirks: [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License and source

U.S. public domain ([terms](../../README.md#license)). Source: `s3://noaa-eri-pds/2020_Nashville_Tornado/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/nashville/index.html>.
How this index is built: [provenance](../../README.md#provenance).
