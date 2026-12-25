# Agent guide: 2025 Midwest Flood

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/items.parquet` (NOAA folder `s3://noaa-eri-pds/2025_Midwest_Flood/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20250410a_RGB`: 2025-04-10; bbox -86.025, 36.775, -85.687, 37.075
- `20250412a_RGB`: 2025-04-12; bbox -85.913, 37.612, -84.525, 38.388
- `20250412b_RGB`: 2025-04-12; bbox -85.975, 37.187, -85.637, 37.363
- `20250412c_RGB`: 2025-04-12; bbox -86.125, 37.487, -85.425, 37.888
- `20250412d_RGB`: 2025-04-12; bbox -86.563, 36.800, -85.737, 37.138
- `20250413a_RGB`: 2025-04-13; bbox -87.650, 36.600, -87.300, 37.088

## Pixel CRS of the tiles

- EPSG:4326: 4,083 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-85.6937, 37.0187))
ORDER BY datetime DESC LIMIT 1;
```
