# Agent guide: Hurricane Melissa (2025)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/items.parquet` (NOAA folder `s3://noaa-eri-pds/2025_Hurricane_Melissa/`).

## Flights (`"eri:flight"`) and their dates

- `20251031a_RGB`: 2025-10-31
- `20251031b_RGB`: 2025-10-31
- `20251101a_RGB`: 2025-11-01
- `20251102a_RGB`: 2025-11-02
- `20251102b_RGB`: 2025-11-02
- `20251103a_RGB`: 2025-11-03
- `20251104a_RGB`: 2025-11-04
- `20251104b_RGB`: 2025-11-04
- `20251105a_RGB`: 2025-11-05
- `20251105b_RGB`: 2025-11-05
- `20251106a_RGB`: 2025-11-06
- `20251106b_RGB`: 2025-11-06

## Pixel CRS of the tiles

- EPSG:4326: 3,344 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-77.6937, 17.8563))
ORDER BY datetime DESC LIMIT 1;
```
