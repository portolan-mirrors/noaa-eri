# Agent guide: Hurricane Isaac (2012)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/items.parquet` (NOAA folder `s3://noaa-eri-pds/2012_Hurricane_Isaac/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `aug31aJpegTiles_GCS_NAD83`: 2012-08-31; bbox -90.300, 28.900, -89.125, 29.700
- `aug31bJpegTiles_GCS_NAD83`: 2012-08-31; bbox -89.150, 30.275, -88.425, 30.425
- `aug31cJpegTiles_GCS_NAD83`: 2012-08-31; bbox -90.075, 29.125, -89.025, 30.000
- `aug31dJpegTiles_GCS_NAD83`: 2012-08-31; bbox -89.925, 30.100, -88.425, 30.425
- `sep01aJpegTiles_GCS_NAD83`: 2012-09-01; bbox -89.825, 29.625, -88.100, 30.275
- `sep01bJpegTiles_GCS_NAD83`: 2012-09-01; bbox -90.575, 29.025, -89.025, 30.325
- `sep01cJpegTiles_GCS_NAD83`: 2012-09-01; bbox -88.500, 30.200, -87.425, 30.450
- `sep02aJpegTiles_GCS_NAD83`: 2012-09-02; bbox -90.175, 29.100, -88.825, 30.425
- `sep02bJpegTiles_GCS_NAD83`: 2012-09-02; bbox -89.600, 30.150, -88.575, 30.475
- `sep03aJpegTiles_GCS_NAD83`: 2012-09-03; bbox -90.175, 29.825, -89.550, 30.050
- `sep03bJpegTiles_GCS_NAD83`: 2012-09-03; bbox -90.200, 29.850, -88.925, 30.475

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
