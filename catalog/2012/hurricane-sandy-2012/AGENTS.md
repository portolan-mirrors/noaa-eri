# Agent guide: Hurricane Sandy (2012)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-sandy-2012/items.parquet` (NOAA folder `s3://noaa-eri-pds/2012_Hurricane_Sandy/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `nov01aJpegTiles_GCS_NAD83`: 2012-11-01; bbox -74.375, 39.750, -73.850, 40.950
- `nov01bJpegTiles_GCS_NAD83`: 2012-11-01; bbox -76.375, 36.450, -75.375, 38.200
- `nov01cJpegTiles_GCS_NAD83`: 2012-11-01; bbox -74.300, 39.500, -74.075, 39.875
- `nov01dJpegTiles_GCS_NAD83`: 2012-11-01; bbox -75.000, 38.900, -74.350, 39.425
- `nov02aJpegTiles_GCS_NAD83`: 2012-11-02; bbox -73.700, 40.775, -72.700, 41.000
- `nov02bJpegTiles_GCS_NAD83`: 2012-11-02; bbox -74.325, 40.450, -73.850, 40.975
- `nov02cJpegTiles_GCS_NAD83`: 2012-11-02; bbox -73.650, 41.000, -73.075, 41.175
- `nov03aJpegTiles_GCS_NAD83`: 2012-11-03; bbox -74.475, 40.425, -73.900, 40.975
- `nov03bJpegTiles_GCS_NAD83`: 2012-11-03; bbox -74.150, 40.500, -73.100, 40.950
- `nov04aJpegTiles_GCS_NAD83`: 2012-11-04; bbox -74.225, 39.725, -72.450, 40.900
- `nov04bJpegTiles_GCS_NAD83`: 2012-11-04; bbox -74.325, 39.425, -74.000, 40.300
- `nov04cJpegTiles_GCS_NAD83`: 2012-11-04; bbox -72.525, 40.800, -71.800, 41.100
- `nov05aJpegTiles_GCS_NAD83`: 2012-11-05; bbox -74.925, 38.925, -74.050, 40.225
- `nov05bJpegTiles_GCS_NAD83`: 2012-11-05; bbox -74.575, 39.575, -74.050, 40.550
- `nov06aJpegTiles_GCS_NAD83`: 2012-11-06; bbox -74.225, 39.750, -72.250, 41.450
- `nov06bJpegTiles_GCS_NAD83`: 2012-11-06; bbox -74.800, 39.225, -74.075, 39.925
- `oct31aJpegTiles_GCS_NAD83`: 2012-10-31; bbox -74.875, 38.925, -74.250, 39.525
- `oct31bJpegTiles_GCS_NAD83`: 2012-10-31; bbox -74.150, 39.675, -74.000, 40.175
- `oct31cJpegTiles_GCS_NAD83`: 2012-10-31; bbox -75.225, 38.025, -75.050, 38.550

## Pixel CRS of the tiles

- EPSG:4269: 2,563 tiles

## Quirks of this event

- 2,563 tiles use lossy JPEG compression inside the GeoTIFF.
- 2,563 tiles have no mask: no alpha band, no nodata value and no mask band. Black pixels around the imaged area read as data. This mirror's overview treats pure black as transparent in these tiles.

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-sandy-2012/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-74.2625, 39.5125))
ORDER BY datetime DESC LIMIT 1;
```
