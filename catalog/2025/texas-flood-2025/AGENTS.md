# Agent guide: 2025 Texas Flood

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/items.parquet` (NOAA folder `s3://noaa-eri-pds/2025_Texas_Flood/`).

## Flights (`"eri:flight"`) and their dates

- `20250710a_RGB`: 2025-07-10
- `20250711a_RGB`: 2025-07-11
- `20250711b_RGB`: 2025-07-11
- `20250712a_RGB`: 2025-07-12
- `20250712b_RGB`: 2025-07-12
- `20250714a_RGB`: 2025-07-14
- `20250716a_RGB`: 2025-07-16
- `20250717a_RGB`: 2025-07-17
- `20250719a_RGB`: 2025-07-19
- `20250719b_RGB`: 2025-07-19
- `20250720a_RGB`: 2025-07-20
- `20250721a_RGB`: 2025-07-21
- `20250721b_RGB`: 2025-07-21
- `20250722a_RGB`: 2025-07-22

## Pixel CRS of the tiles

- EPSG:4326: 5,768 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-98.1562, 30.8312))
ORDER BY datetime DESC LIMIT 1;
```
