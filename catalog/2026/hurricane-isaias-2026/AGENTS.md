# Agent guide: Hurricane Isaias (2026)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2026/hurricane-isaias-2026/items.parquet` (NOAA folder `s3://noaa-eri-pds/2026_Hurricane_Isaias/`).

## Flights (`"eri:flight"`) and their dates

- `20261010a_RGB`: 2026-10-10
- `20261011a_RGB`: 2026-10-11
- `20261011b_RGB`: 2026-10-11
- `20261012a_RGB`: 2026-10-12
- `20261012b_RGB`: 2026-10-12
- `20261013a_RGB`: 2026-10-13

## Pixel CRS of the tiles

- EPSG:4326: 5,599 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/hurricane-isaias-2026/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-85.2687, 29.7812))
ORDER BY datetime DESC LIMIT 1;
```
