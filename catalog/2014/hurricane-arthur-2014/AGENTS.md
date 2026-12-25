# Agent guide: Hurricane Arthur (2014)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/items.parquet` (NOAA folder `s3://noaa-eri-pds/2014_Hurricane_Arthur/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20140702aOblique`: 2014-07-02; bbox -76.105, 35.186, -75.457, 36.940
- `20140704aOblique`: 2014-07-04; bbox -76.105, 35.445, -75.452, 36.939
- `20140704bOblique`: 2014-07-04; bbox -75.809, 35.180, -75.475, 36.105

## Pixel CRS of the tiles

- none: 1,177 tiles

## Quirks of this event

- 1,177 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,177 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data.
- 1,177 tiles are oblique photos with no geotransform (`eri:georeferencing` = none). Their footprints are NOAA's approximate bounding boxes; they are not map-projected. With no map-projected tile, the event has no overview; its thumbnail draws the footprints.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-76.0498, 36.9359))
ORDER BY datetime DESC LIMIT 1;
```
