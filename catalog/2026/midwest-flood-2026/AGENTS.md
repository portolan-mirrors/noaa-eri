# Agent guide: 2026 Midwest Flood

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/items.parquet` (NOAA folder `s3://noaa-eri-pds/2026_Midwest_Flood/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20260129a_RGB`: 2026-01-29; bbox -89.088, 34.975, -87.600, 35.463
- `20260129b_RGB`: 2026-01-29; bbox -89.150, 35.050, -88.700, 35.363
- `20260130a_RGB`: 2026-01-30; bbox -90.013, 33.612, -89.487, 34.400
- `20260201a_RGB`: 2026-02-01; bbox -91.100, 33.312, -87.575, 35.300

## Pixel CRS of the tiles

- EPSG:4326: 5,520 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-87.6063, 35.2687))
ORDER BY datetime DESC LIMIT 1;
```
