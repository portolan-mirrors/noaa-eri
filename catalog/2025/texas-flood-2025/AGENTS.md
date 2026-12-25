# Agent guide: 2025 Texas Flood

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/items.parquet` (NOAA folder `s3://noaa-eri-pds/2025_Texas_Flood/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20250710a_RGB`: 2025-07-10; bbox -98.325, 30.512, -98.150, 30.888
- `20250711a_RGB`: 2025-07-11; bbox -98.850, 30.350, -97.837, 31.238
- `20250711b_RGB`: 2025-07-11; bbox -99.450, 29.962, -98.975, 30.125
- `20250712a_RGB`: 2025-07-12; bbox -99.175, 29.825, -98.900, 30.075
- `20250712b_RGB`: 2025-07-12; bbox -98.038, 30.412, -97.462, 30.738
- `20250714a_RGB`: 2025-07-14; bbox -100.575, 30.862, -99.750, 31.600
- `20250716a_RGB`: 2025-07-16; bbox -98.300, 30.337, -97.887, 30.775
- `20250717a_RGB`: 2025-07-17; bbox -98.300, 30.337, -97.700, 31.000
- `20250719a_RGB`: 2025-07-19; bbox -98.050, 30.575, -96.950, 31.013
- `20250719b_RGB`: 2025-07-19; bbox -100.075, 29.375, -99.700, 30.025
- `20250720a_RGB`: 2025-07-20; bbox -99.450, 29.950, -99.037, 30.225
- `20250721a_RGB`: 2025-07-21; bbox -97.713, 30.550, -96.912, 30.825
- `20250721b_RGB`: 2025-07-21; bbox -98.975, 29.912, -98.600, 30.038
- `20250722a_RGB`: 2025-07-22; bbox -99.188, 29.862, -98.850, 30.163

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
