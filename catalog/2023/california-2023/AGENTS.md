# Agent guide: 2023 California

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/items.parquet` (NOAA folder `s3://noaa-eri-pds/2023_California/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20230123a_RGB`: 2023-01-23; bbox -123.013, 37.962, -122.462, 38.775
- `20230124a_RGB`: 2023-01-24; bbox -122.850, 38.425, -122.312, 38.863
- `20230124b_RGB`: 2023-01-24; bbox -124.225, 37.962, -122.862, 40.175
- `20230125a_RGB`: 2023-01-25; bbox -122.550, 36.775, -121.712, 37.825
- `20230125b_RGB`: 2023-01-25; bbox -122.938, 36.112, -121.600, 38.063
- `20230126a_RGB`: 2023-01-26; bbox -124.625, 40.100, -124.000, 43.750
- `20230127a_RGB`: 2023-01-27; bbox -121.688, 33.687, -118.325, 36.175
- `20230129a_RGB`: 2023-01-29; bbox -124.775, 43.687, -122.687, 48.438
- `20230204a_RGB`: 2023-02-04; bbox -120.475, 32.525, -117.075, 34.113
- `20230206a_RGB`: 2023-02-06; bbox -118.663, 32.550, -117.075, 33.775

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
