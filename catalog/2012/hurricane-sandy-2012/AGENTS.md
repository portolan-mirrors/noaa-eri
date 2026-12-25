# Agent guide: Hurricane Sandy (2012)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-sandy-2012/items.parquet` (NOAA folder `s3://noaa-eri-pds/2012_Hurricane_Sandy/`).

## Flights (`"eri:flight"`) and their dates

- `nov01aJpegTiles_GCS_NAD83`: 2012-11-01
- `nov01bJpegTiles_GCS_NAD83`: 2012-11-01
- `nov01cJpegTiles_GCS_NAD83`: 2012-11-01
- `nov01dJpegTiles_GCS_NAD83`: 2012-11-01
- `nov02aJpegTiles_GCS_NAD83`: 2012-11-02
- `nov02bJpegTiles_GCS_NAD83`: 2012-11-02
- `nov02cJpegTiles_GCS_NAD83`: 2012-11-02
- `nov03aJpegTiles_GCS_NAD83`: 2012-11-03
- `nov03bJpegTiles_GCS_NAD83`: 2012-11-03
- `nov04aJpegTiles_GCS_NAD83`: 2012-11-04
- `nov04bJpegTiles_GCS_NAD83`: 2012-11-04
- `nov04cJpegTiles_GCS_NAD83`: 2012-11-04
- `nov05aJpegTiles_GCS_NAD83`: 2012-11-05
- `nov05bJpegTiles_GCS_NAD83`: 2012-11-05
- `nov06aJpegTiles_GCS_NAD83`: 2012-11-06
- `nov06bJpegTiles_GCS_NAD83`: 2012-11-06
- `oct31aJpegTiles_GCS_NAD83`: 2012-10-31
- `oct31bJpegTiles_GCS_NAD83`: 2012-10-31
- `oct31cJpegTiles_GCS_NAD83`: 2012-10-31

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
