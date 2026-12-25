# Agent guide: Hurricane Helene (2024)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-helene-2024/items.parquet` (NOAA folder `s3://noaa-eri-pds/2024_Hurricane_Helene/`).

## Flights (`"eri:flight"`) and their dates

- `20240927a_RGB`: 2024-09-27
- `20240927b_RGB`: 2024-09-27
- `20240928a_RGB`: 2024-09-28
- `20240928b_RGB`: 2024-09-28
- `20240929a_RGB`: 2024-09-29
- `20240929b_RGB`: 2024-09-29
- `20240930a_RGB`: 2024-09-30
- `20240930b_RGB`: 2024-09-30
- `20240930c_RGB`: 2024-09-30
- `20241001a_RGB`: 2024-10-01
- `20241001b_RGB`: 2024-10-01
- `20241002a_RGB`: 2024-10-02
- `20241002b_RGB`: 2024-10-02
- `20241002c_RGB`: 2024-10-02
- `20241005a_RGB`: 2024-10-05
- `20241005b_RGB`: 2024-10-05
- `20241006a_RGB`: 2024-10-06
- `20241006b_RGB`: 2024-10-06
- `20241007a_RGB`: 2024-10-07
- `20241008a_RGB`: 2024-10-08

## Pixel CRS of the tiles

- EPSG:4326: 9,576 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-helene-2024/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-85.0187, 29.5938))
ORDER BY datetime DESC LIMIT 1;
```
