# Hurricane Melissa (2025): NOAA emergency response imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/collection.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

Imagery NOAA's National Geodetic Survey flew after Hurricane Melissa (2025) to support emergency response. NOAA's viewer page for the event says: "This imagery was acquired by the NOAA Remote Sensing Division to support NOAA homeland security and emergency response requirements."

This collection holds 3,344 tiles (861.9 GB) from 12 flights on
7 days from 2025-10-31 to 2025-11-06, within longitude -78.388 to -76.387
and latitude 17.812 to 18.563. Each item is one tile; its asset links the GeoTIFF in place in
NOAA's bucket. Nothing is copied. Read the [agent guide](AGENTS.md) before querying.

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

GSD is the ground sample distance, computed from the pixel size. CRS is the one each file declares, or the
inferred zone for files that declare none.

## Files

- `items.parquet`: the item index (stac-geoparquet), one row per tile: <https://data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/items.parquet>
- `overview.tif`: an RGBA overview mosaic built from the tiles' internal overviews, for browsing only.
- `thumbnail.png`: the overview over a basemap, framed 3:2, with an orange halo around the imagery so that thin flight lines show.

## Quickstart

Tiles and gigabytes per flight, from the published index:

```sql
INSTALL spatial; LOAD spatial;
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e9, 1) AS gb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/items.parquet')
GROUP BY 1 ORDER BY 1;
```

The tiles that cover one point, newest first, with their URLs:

```sql
SELECT id, datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-77.6937, 17.8563))
ORDER BY datetime DESC;
```

```sql
-- claim check: the index holds 3,344 tiles
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/items.parquet') HAVING count(*) <> 3344;
```

```sql
-- claim check: every tile is a cloud-optimized GeoTIFF
SELECT id FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/items.parquet')
WHERE NOT "eri:cog";
```

## Known limitations

- NOAA's viewer page states: "The data provided on this site is for informational and planning purposes only. Absolutely no accuracy or completeness guarantee is implied or intended."
- The catalog-wide quirks (footprints are tile extents, flights overlap, CRSs differ between events)
  are in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## License

U.S. federal government work, in the public domain in the United States. NOAA's terms on the [Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/) say the data "are open to the public and can be used as desired". NOAA requests attribution for unaltered data and asks that no one state or imply NOAA endorsement, or present modified data as original NOAA data. The STAC `license` field is `other`, with links to those terms.

## Source and provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division ([program page](https://www.ngs.noaa.gov/RSD/erp.shtml)).
The tiles are under `s3://noaa-eri-pds/2025_Hurricane_Melissa/`. NOAA's viewer for this event: <https://storms.ngs.noaa.gov/storms/melissa/index.html>. This mirror's index is built from the bucket
listing and each tile's GeoTIFF header, and cross-checked against NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`).
