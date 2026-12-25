# AGENTS.md: NOAA Emergency Response Imagery

Guidance for agents and automated clients. Every claim here is quoted from a source or measured from
the data. The public root is <https://data.source.coop/portolan-mirrors/noaa-eri/catalog.json>.

## What this catalog holds

- Root → one catalog per year (`<year>/catalog.json`) → one collection per NOAA event folder
  (`<year>/<event-id>/collection.json`) → one catalog per NOAA flight folder → grid-cell catalogs →
  one item per tile. Each grid-cell catalog links at most 19 items; the cells have no meaning in
  NOAA's data. The catalogs above them (root, years, events, flights) can have more children.
- Collection ids are NOAA's event folder names, lowercased, with `_` turned into `-` and the year
  moved to the end: `2024_Hurricane_Helene` → `hurricane-helene-2024`. The folder name is in the
  collection's `eri:prefix` and in every item's `eri:event`.
- Each collection has `items.parquet` (stac-geoparquet, one row per tile, the `collection-mirror`
  asset), `overview.tif` (an RGBA COG mosaic, assets with roles `visual` and `overview`) and
  `thumbnail.png`. Hurricane Arthur (2014) has no overview: all its tiles are oblique photos.
- The imagery is never copied. `assets.image.href` is an HTTPS URL in NOAA's bucket
  `s3://noaa-eri-pds` (us-east-1, public, no credentials, CORS open).

## How to read it

Query the indexes, not the item JSON. The Hurricane Helene (2024) tiles over Asheville, North Carolina:

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, gsd, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-helene-2024/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-82.55, 35.595))
ORDER BY datetime;
```

Every event at once. The indexes share one schema except for columns an event does not use (for
example `eri:crs_inferred`), so read them with `union_by_name`. HTTPS cannot glob; list the files from
the year catalogs, or glob over S3 (the bucket allows anonymous listing):

```sql
SET s3_region = 'us-west-2';
SELECT collection, count(*) AS tiles, min(datetime) AS first, max(datetime) AS last
FROM read_parquet('s3://us-west-2.opendata.source.coop/portolan-mirrors/noaa-eri/*/*/items.parquet',
                  union_by_name = true)
GROUP BY 1 ORDER BY 2 DESC LIMIT 5;
```

Open a tile with GDAL: prefix the href with `/vsicurl/`, or use `s3://noaa-eri-pds/<key>` with
`AWS_NO_SIGN_REQUEST=YES`. In Python:

```python
import rasterio

url = "https://noaa-eri-pds.s3.amazonaws.com/2024_Hurricane_Helene/20240927a_RGB/20240927aC0850215w293600n.tif"
with rasterio.Env(AWS_NO_SIGN_REQUEST="YES", GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"):
    with rasterio.open(url) as ds:
        print(ds.crs, ds.res, ds.count, ds.overviews(1))
        thumb = ds.read(out_shape=(ds.count, 256, 256))  # served from an internal overview
```

## Columns of items.parquet

Each collection's `items` asset lists every column with a description (`table:columns`). The ones that
matter:

- `id`: the tile file stem, lowercased. Unique within a collection only; a stem two flights of one
  event share is prefixed with the flight id.
- `datetime`: the acquisition day at 12:00 UTC. NOAA records days, not times. `eri:date_source` says
  whether the day came from NOAA's index (`noaa-index`) or from the flight folder name
  (`flight-name`, for tiles the index does not list yet). The pre-event collections of 2022, 2023, 2025
  and 2026 are all dated January 1 in NOAA's index: a placeholder.
- `eri:flight`: NOAA's flight folder, such as `20240927a_RGB` (date, then a letter per flight that day).
- `eri:georeferencing`: `full`, `transform-only` (a UTM geotransform but no CRS in the file) or `none`
  (oblique photos).
- `eri:cog`, `eri:compression`, `eri:overviews`, `eri:bands`, `eri:mask`, `eri:nodata`: what the
  GeoTIFF header says.
- `proj:code`, `proj:shape`, `proj:transform`: the file's own CRS and grid. `proj:code` is null when
  the file declares no CRS. For `transform-only` tiles, `eri:crs_inferred` then holds the NAD83 UTM
  zone that places the tile on NOAA's footprint. Oblique photos (`eri:georeferencing` = `none`) have
  no CRS, no usable transform and no inferred zone: their footprint is NOAA's approximate box, and the
  pixels cannot be reprojected. A collection's index leaves out a column that none of its tiles uses
  (Hurricane Arthur 2014 has no `proj:code` or `eri:crs_inferred` column).
- `gsd`: metres, approximate, from the pixel size.
- `assets.image."file:size"` and `assets.image."file:checksum"` (sha256 multihash). A tile not hashed
  yet has no checksum.

## Join keys

- (`collection`, `id`) identifies a tile across the catalog.
- `assets.image.href` minus `https://noaa-eri-pds.s3.amazonaws.com/`, percent-decoded once, is the
  object key in NOAA's bucket. The href equals the `assets.visual.href` of NOAA's own index
  (`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`) for every tile that index lists.
  NOAA's `id` column holds numbers (as text), not file names; join on the href instead.
- `"eri:flight"`, lowercased with each run of characters other than a-z and 0-9 turned into `-`, is
  the id and directory of the flight subcatalog (leading and trailing `-` dropped): `20240927a_RGB` →
  `20240927a-rgb`.
- `"eri:etag"` is the ETag of the tile's object key in NOAA's bucket listing.
- Pre-event and event collections of the same area join spatially (`ST_Intersects` on `geometry`).

## Quirks that produce wrong answers

- Footprints are axis-aligned boxes: each tile's extent, not the shape of the valid pixels. A point
  inside a footprint can fall on fill. How a tile marks fill is in `eri:mask`: `alpha` (the fourth
  band), `nodata` (`eri:nodata`, which GDAL then uses instead of the alpha band), `internal` (a mask
  band in the file, in the 2020 events; in the tiles sampled its overview levels mark every pixel
  valid, so a reduced-resolution read shows the black collar) or `none` (3-band tiles with neither,
  where black fill reads as data).
- Flights overlap. Several tiles, from different flights or days, can cover one point; sort on
  `datetime` and pick.
- CRSs differ between events: WGS 84 (EPSG:4326) for recent events, NAD83 (EPSG:4269) for some older
  ones, and UTM metres with no declared CRS for others. Read `proj:code` and `eri:crs_inferred`.
  Footprints and bboxes in the indexes are always WGS 84; reproject before mixing pixels of tiles in
  different CRSs.
- NOAA's bucket holds more than the tiles: raw camera frames (`raw/`), orthorectified frames
  (`ortho-cogs/`), per-flight mosaics, tar archives and tile indexes. This catalog indexes the tiles
  only. The 2005 Hurricane Wilma folder is left out: its 1,440 GeoTIFFs carry no georeferencing and
  NOAA's index omits them too.
- The overview COGs are browsing aids at roughly 2,048 pixels across an event. Never measure on them.

## Provenance

Built by `tools/` in <https://github.com/portolan-mirrors/noaa-eri> from the bucket listing, each tile's
GeoTIFF header (read with GDAL) and NOAA's index. Checksums are sha256 of each tile's bytes, computed by
streaming the tile once. A collection's `updated` is the last time its items changed. Report errors at <https://github.com/portolan-mirrors/noaa-eri/issues>.
