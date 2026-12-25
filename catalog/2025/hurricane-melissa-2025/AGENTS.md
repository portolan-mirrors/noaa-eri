# Agent guide: Hurricane Melissa (2025)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/items.parquet` (NOAA folder `s3://noaa-eri-pds/2025_Hurricane_Melissa/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20251031a_RGB`: 2025-10-31; bbox -78.063, 17.812, -77.687, 18.475
- `20251031b_RGB`: 2025-10-31; bbox -78.050, 18.437, -77.587, 18.563
- `20251101a_RGB`: 2025-11-01; bbox -78.350, 17.937, -77.487, 18.275
- `20251102a_RGB`: 2025-11-02; bbox -78.100, 18.087, -77.912, 18.325
- `20251102b_RGB`: 2025-11-02; bbox -77.825, 17.975, -76.387, 18.275
- `20251103a_RGB`: 2025-11-03; bbox -77.850, 18.075, -77.312, 18.513
- `20251104a_RGB`: 2025-11-04; bbox -76.850, 17.812, -76.387, 18.250
- `20251104b_RGB`: 2025-11-04; bbox -78.388, 18.225, -78.050, 18.325
- `20251105a_RGB`: 2025-11-05; bbox -78.000, 18.325, -77.450, 18.500
- `20251105b_RGB`: 2025-11-05; bbox -78.025, 17.837, -77.662, 18.388
- `20251106a_RGB`: 2025-11-06; bbox -77.375, 17.912, -77.037, 18.238
- `20251106b_RGB`: 2025-11-06; bbox -77.963, 18.062, -76.775, 18.513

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
