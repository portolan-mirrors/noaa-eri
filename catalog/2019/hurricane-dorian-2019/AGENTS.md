# Agent guide: Hurricane Dorian (2019)

Read the catalog's [AGENTS.md](../../AGENTS.md) first: it covers what is common to every event. This file
covers what is specific to this one.

## Where to query

- Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/items.parquet`. One row per tile. Filter on `"eri:flight"`, `datetime` or `geometry`, then read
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

- EPSG:4326: 3,754 tiles

Footprints and bboxes in the index are always WGS 84. A tile's pixels are in the CRS above; reproject before
mixing tiles of different CRSs.

## Quirks of this event

- 3,754 tiles use lossy JPEG compression inside the GeoTIFF.
- 3,754 tiles declare nodata 0. GDAL masks them by that value and ignores any alpha band, so true black pixels inside the image read as nodata too.

## Recipe: the newest tile at a point

```sql
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-80.1125, 25.7875))
ORDER BY datetime DESC LIMIT 1;
```

## Related collections

The other collections filed under 2019 are listed in the [year catalog](../README.md). A pre-event collection and an event collection join on `geometry` (`ST_Intersects`) for before-and-after comparisons where both cover a place.

## Provenance

Listing of `s3://noaa-eri-pds/2019_Hurricane_Dorian/`, GeoTIFF headers read with GDAL, and dates from NOAA's index
(`eri:date_source`). The `updated` field of collection.json is the last time this event's items changed.
