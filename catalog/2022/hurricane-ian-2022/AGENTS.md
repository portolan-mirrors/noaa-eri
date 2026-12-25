# Agent guide: Hurricane Ian (2022)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/items.parquet` (NOAA folder `s3://noaa-eri-pds/2022_Hurricane_Ian/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20220929a_RGB`: 2022-09-29; bbox -82.275, 26.400, -81.787, 26.988
- `20220930a_RGB`: 2022-09-30; bbox -82.500, 26.387, -81.925, 27.163
- `20220930b_RGB`: 2022-09-30; bbox -82.300, 25.875, -81.625, 27.038
- `20220930c_RGB`: 2022-09-30; bbox -82.200, 25.750, -81.300, 26.788
- `20220930d_RGB`: 2022-09-30; bbox -82.300, 25.875, -81.625, 27.038
- `20221001a_RGB`: 2022-10-01; bbox -83.013, 24.500, -80.400, 25.100
- `20221001b_RGB`: 2022-10-01; bbox -82.838, 26.712, -82.062, 27.675
- `20221001c_RGB`: 2022-10-01; bbox -81.300, 28.400, -80.500, 29.775
- `20221002a_RGB`: 2022-10-02; bbox -81.463, 29.087, -79.812, 32.988
- `20221002b_RGB`: 2022-10-02; bbox -81.550, 30.112, -78.462, 33.963
- `20221002c_RGB`: 2022-10-02; bbox -80.975, 32.000, -79.787, 32.788
- `20221002d_RGB`: 2022-10-02; bbox -79.925, 32.725, -79.137, 33.500
- `20221003a_RGB`: 2022-10-03; bbox -79.263, 33.100, -79.087, 33.488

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
