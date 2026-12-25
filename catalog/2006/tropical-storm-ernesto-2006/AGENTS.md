# Agent guide: Tropical Storm Ernesto (2006)

Read the catalog's [AGENTS.md](../../AGENTS.md) first: it covers what is common to every event. This file
covers what is specific to this one.

## Where to query

- Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2006/tropical-storm-ernesto-2006/items.parquet`. One row per tile. Filter on `"eri:flight"`, `datetime` or `geometry`, then read
  `assets.image.href`.
- Each tile is one GeoTIFF in NOAA's bucket; open it with GDAL over HTTPS (`/vsicurl/`) or S3 without
  credentials (`s3://noaa-eri-pds/...`, us-east-1).

## Join keys

- `id` is unique within this collection only. Use (`collection`, `id`) across events.
- `"eri:flight"` is NOAA's flight folder and the id source of the flight subcatalogs
  (lowercased, `_` to `-`).
- `assets.image.href` minus `https://noaa-eri-pds.s3.amazonaws.com/`, percent-decoded once, is the object key in
  `s3://noaa-eri-pds`. `"eri:etag"` is the key's ETag in the bucket listing.

## Coordinate reference systems here

- EPSG:26918: 1,087 tiles

Footprints and bboxes in the index are always WGS 84. A tile's pixels are in the CRS above; reproject before
mixing tiles of different CRSs.

## Quirks of this event

- 1,087 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,087 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 1,087 tiles carry a geotransform in UTM metres but declare no CRS (`proj:code` null). The UTM zone that places each tile on NOAA's footprint is in `eri:crs_inferred` (EPSG:26918, NAD83). Assign it before use, e.g. `gdal_translate -a_srs EPSG:<code>`. The footprints come from NOAA's index.

## Recipe: the newest tile at a point

```sql
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2006/tropical-storm-ernesto-2006/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-78.5292, 33.8688))
ORDER BY datetime DESC LIMIT 1;
```

## Related collections

The other collections filed under 2006 are listed in the [year catalog](../README.md). A pre-event collection and an event collection join on `geometry` (`ST_Intersects`) for before-and-after comparisons where both cover a place.

## Provenance

Listing of `s3://noaa-eri-pds/2006_Tropical_Storm_Ernesto/`, GeoTIFF headers read with GDAL, and dates from NOAA's index
(`eri:date_source`). The `updated` field of collection.json is the last time this event's items changed.
