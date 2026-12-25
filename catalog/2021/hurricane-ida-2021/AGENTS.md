# Agent guide: Hurricane Ida (2021)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/items.parquet` (NOAA folder `s3://noaa-eri-pds/2021_Hurricane_Ida/`).

## Flights (`"eri:flight"`) and their dates

- `20210830a_RGB`: 2021-08-30
- `20210830b_RGB`: 2021-08-30
- `20210831a_RGB`: 2021-08-31
- `20210831b_RGB`: 2021-08-31
- `20210901a_RGB`: 2021-09-01
- `20210901b_RGB`: 2021-09-01
- `20210902a_RGB`: 2021-09-02
- `20210902b_RGB`: 2021-09-02

## Pixel CRS of the tiles

- EPSG:4326: 3,953 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-89.9813, 29.8563))
ORDER BY datetime DESC LIMIT 1;
```
