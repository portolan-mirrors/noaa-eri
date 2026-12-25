# Agent guide: Hurricane Sally (2020)

Read the catalog's [AGENTS.md](../../AGENTS.md) first: it covers what is common to every event. This file
covers what is specific to this one.

## Where to query

- Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/items.parquet`. One row per tile. Filter on `"eri:flight"`, `datetime` or `geometry`, then read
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

- EPSG:4326: 1,948 tiles

Footprints and bboxes in the index are always WGS 84. A tile's pixels are in the CRS above; reproject before
mixing tiles of different CRSs.

## Quirks of this event

- 1,948 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,088 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.
- 860 tiles have 3 bands and an internal mask band, which GDAL applies when reading; other software may show the masked collar as black. In the 2020 tiles sampled, the mask band's own overview levels mark every pixel valid, so even GDAL shows the collar black in a reduced-resolution read; treat pure black as fill there.

## Recipe: the newest tile at a point

```sql
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-86.3625, 30.3625))
ORDER BY datetime DESC LIMIT 1;
```

## Related collections

The other collections filed under 2020 are listed in the [year catalog](../README.md). A pre-event collection and an event collection join on `geometry` (`ST_Intersects`) for before-and-after comparisons where both cover a place.

## Provenance

Listing of `s3://noaa-eri-pds/2020_Hurricane_Sally/`, GeoTIFF headers read with GDAL, and dates from NOAA's index
(`eri:date_source`). The `updated` field of collection.json is the last time this event's items changed.
