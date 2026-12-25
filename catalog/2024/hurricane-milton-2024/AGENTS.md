# Agent guide: Hurricane Milton (2024)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/items.parquet` (NOAA folder `s3://noaa-eri-pds/2024_Hurricane_Milton/`).

## Flights (`"eri:flight"`) and their dates

- `20241011a_RGB`: 2024-10-11
- `20241011b_RGB`: 2024-10-11
- `20241011c_RGB`: 2024-10-11
- `20241011d_RGB`: 2024-10-11
- `20241012a_RGB`: 2024-10-12
- `20241012b_RGB`: 2024-10-12
- `20241012c_RGB`: 2024-10-12
- `20241013a_RGB`: 2024-10-13
- `20241013b_RGB`: 2024-10-13
- `20241013c_RGB`: 2024-10-13
- `20241013d_RGB`: 2024-10-13
- `20241014a_RGB`: 2024-10-14
- `20241014b_RGB`: 2024-10-14

## Pixel CRS of the tiles

- EPSG:4326: 5,954 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-82.4188, 27.2062))
ORDER BY datetime DESC LIMIT 1;
```
