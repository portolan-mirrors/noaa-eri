# Agent guide: Hurricane Katrina (2005)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/items.parquet` (NOAA folder `s3://noaa-eri-pds/2005_Hurricane_Katrina/`).

## Flights (`"eri:flight"`) and their dates

- `aug30JpegTiles_GCS_NAD83`: 2005-08-30
- `aug31JpegTiles_GCS_NAD83`: 2005-08-31
- `sep01JpegTiles_GCS_NAD83`: 2005-09-01
- `sep02JpegTiles_GCS_NAD83`: 2005-09-02
- `sep03JpegTiles_GCS_NAD83`: 2005-09-03
- `sep04JpegTiles_GCS_NAD83`: 2005-09-04
- `sep05JpegTiles_GCS_NAD83`: 2005-09-05
- `sep07JpegTiles_GCS_NAD83`: 2005-09-07
- `sep08JpegTiles_GCS_NAD83`: 2005-09-08

## Pixel CRS of the tiles

- EPSG:4269: 1,990 tiles

## Quirks of this event

- 1,990 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,990 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-88.4375, 30.3125))
ORDER BY datetime DESC LIMIT 1;
```
