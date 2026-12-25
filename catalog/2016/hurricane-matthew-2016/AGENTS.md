# Agent guide: Hurricane Matthew (2016)

Read the catalog's [AGENTS.md](../../AGENTS.md) first: it covers what is common to every event. This file
covers what is specific to this one.

## Where to query

- Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/items.parquet`. One row per tile. Filter on `"eri:flight"`, `datetime` or `geometry`, then read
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

- EPSG:4269: 1,045 tiles
- none: 5,177 tiles

Footprints and bboxes in the index are always WGS 84. A tile's pixels are in the CRS above; reproject before
mixing tiles of different CRSs.

## Quirks of this event

- 6,222 tiles use lossy JPEG compression inside the GeoTIFF.
- 6,222 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 5,177 tiles are oblique photos with no geotransform (`eri:georeferencing` = none). Their footprints are NOAA's approximate bounding boxes; they are not map-projected, and the overview leaves them out.

## Recipe: the newest tile at a point

```sql
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-80.5138, 25.0084))
ORDER BY datetime DESC LIMIT 1;
```

## Related collections

The other collections filed under 2016 are listed in the [year catalog](../README.md). A pre-event collection and an event collection join on `geometry` (`ST_Intersects`) for before-and-after comparisons where both cover a place.

## Provenance

Listing of `s3://noaa-eri-pds/2016_Hurricane_Matthew/`, GeoTIFF headers read with GDAL, and dates from NOAA's index
(`eri:date_source`). The `updated` field of collection.json is the last time this event's items changed.
