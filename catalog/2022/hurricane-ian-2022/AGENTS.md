# Agent guide: Hurricane Ian (2022)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/items.parquet` (NOAA folder `s3://noaa-eri-pds/2022_Hurricane_Ian/`).

## Flights (`"eri:flight"`) and their dates

- `20220929a_RGB`: 2022-09-29
- `20220930a_RGB`: 2022-09-30
- `20220930b_RGB`: 2022-09-30
- `20220930c_RGB`: 2022-09-30
- `20220930d_RGB`: 2022-09-30
- `20221001a_RGB`: 2022-10-01
- `20221001b_RGB`: 2022-10-01
- `20221001c_RGB`: 2022-10-01
- `20221002a_RGB`: 2022-10-02
- `20221002b_RGB`: 2022-10-02
- `20221002c_RGB`: 2022-10-02
- `20221002d_RGB`: 2022-10-02
- `20221003a_RGB`: 2022-10-03

## Pixel CRS of the tiles

- EPSG:4326: 13,737 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-81.7938, 26.6812))
ORDER BY datetime DESC LIMIT 1;
```
