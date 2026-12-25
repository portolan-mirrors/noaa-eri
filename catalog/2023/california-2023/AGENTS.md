# Agent guide: 2023 California

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/items.parquet` (NOAA folder `s3://noaa-eri-pds/2023_California/`).

## Flights (`"eri:flight"`) and their dates

- `20230123a_RGB`: 2023-01-23
- `20230124a_RGB`: 2023-01-24
- `20230124b_RGB`: 2023-01-24
- `20230125a_RGB`: 2023-01-25
- `20230125b_RGB`: 2023-01-25
- `20230126a_RGB`: 2023-01-26
- `20230127a_RGB`: 2023-01-27
- `20230129a_RGB`: 2023-01-29
- `20230204a_RGB`: 2023-02-04
- `20230206a_RGB`: 2023-02-06

## Pixel CRS of the tiles

- EPSG:4326: 15,012 tiles

## Quirks of this event

None beyond the catalog-wide ones in the catalog's [AGENTS.md](../../AGENTS.md#quirks-that-produce-wrong-answers).

## Recipe: the newest tile at a point

```sql
INSTALL spatial; LOAD spatial;
SELECT id, "eri:flight", datetime, assets.image.href AS url, gsd
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/items.parquet')
WHERE ST_Intersects(geometry, ST_Point(-122.4688, 38.4313))
ORDER BY datetime DESC LIMIT 1;
```
