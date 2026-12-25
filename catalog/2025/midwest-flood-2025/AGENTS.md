# Agent guide: 2025 Midwest Flood

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/items.parquet` (NOAA folder `s3://noaa-eri-pds/2025_Midwest_Flood/`).

## Flights (`"eri:flight"`) and their dates

- `20250410a_RGB`: 2025-04-10
- `20250412a_RGB`: 2025-04-12
- `20250412b_RGB`: 2025-04-12
- `20250412c_RGB`: 2025-04-12
- `20250412d_RGB`: 2025-04-12
- `20250413a_RGB`: 2025-04-13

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
