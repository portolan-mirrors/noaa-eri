# Agent guide: Hurricane Nicole (2022)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-nicole-2022/items.parquet` (NOAA folder `s3://noaa-eri-pds/2022_Hurricane_Nicole/`).

## Flights (`"eri:flight"`) and their dates

- `20221112a_RGB`: 2022-11-12
- `20221113a_RGB`: 2022-11-13
- `20221114a_RGB`: 2022-11-14
- `20221115a_RGB`: 2022-11-15

## Pixel CRS of the tiles

- EPSG:4326: 2,232 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-nicole-2022/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-80.8063, 28.9062))
ORDER BY datetime DESC LIMIT 1;
```
