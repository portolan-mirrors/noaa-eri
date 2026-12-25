# Agent guide: Hurricane Isaac (2012)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/items.parquet` (NOAA folder `s3://noaa-eri-pds/2012_Hurricane_Isaac/`).

## Flights (`"eri:flight"`) and their dates

- `aug31aJpegTiles_GCS_NAD83`: 2012-08-31
- `aug31bJpegTiles_GCS_NAD83`: 2012-08-31
- `aug31cJpegTiles_GCS_NAD83`: 2012-08-31
- `aug31dJpegTiles_GCS_NAD83`: 2012-08-31
- `sep01aJpegTiles_GCS_NAD83`: 2012-09-01
- `sep01bJpegTiles_GCS_NAD83`: 2012-09-01
- `sep01cJpegTiles_GCS_NAD83`: 2012-09-01
- `sep02aJpegTiles_GCS_NAD83`: 2012-09-02
- `sep02bJpegTiles_GCS_NAD83`: 2012-09-02
- `sep03aJpegTiles_GCS_NAD83`: 2012-09-03
- `sep03bJpegTiles_GCS_NAD83`: 2012-09-03

## Pixel CRS of the tiles

- EPSG:4269: 1,606 tiles

## Quirks of this event

- 1,606 tiles use lossy JPEG compression inside the GeoTIFF.
- 1,606 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-89.1375, 28.9625))
ORDER BY datetime DESC LIMIT 1;
```
