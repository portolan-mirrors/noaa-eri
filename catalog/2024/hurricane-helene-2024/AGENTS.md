# Agent guide: Hurricane Helene (2024)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-helene-2024/items.parquet` (NOAA folder `s3://noaa-eri-pds/2024_Hurricane_Helene/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20240927a_RGB`: 2024-09-27; bbox -85.750, 29.575, -85.012, 30.175
- `20240927b_RGB`: 2024-09-27; bbox -85.213, 29.562, -84.162, 30.200
- `20240928a_RGB`: 2024-09-28; bbox -83.713, 29.450, -83.337, 29.975
- `20240928b_RGB`: 2024-09-28; bbox -83.438, 27.887, -82.437, 29.713
- `20240929a_RGB`: 2024-09-29; bbox -83.100, 27.900, -82.575, 29.225
- `20240929b_RGB`: 2024-09-29; bbox -82.788, 27.200, -82.475, 27.850
- `20240930a_RGB`: 2024-09-30; bbox -82.575, 27.587, -82.325, 27.988
- `20240930b_RGB`: 2024-09-30; bbox -82.875, 27.687, -82.687, 28.238
- `20240930c_RGB`: 2024-09-30; bbox -82.600, 26.900, -82.312, 27.325
- `20241001a_RGB`: 2024-10-01; bbox -82.850, 27.825, -82.337, 28.150
- `20241001b_RGB`: 2024-10-01; bbox -82.863, 27.850, -82.812, 27.938
- `20241002a_RGB`: 2024-10-02; bbox -82.763, 27.687, -82.462, 28.088
- `20241002b_RGB`: 2024-10-02; bbox -82.788, 28.200, -82.587, 28.550
- `20241002c_RGB`: 2024-10-02; bbox -83.463, 28.500, -82.512, 29.713
- `20241005a_RGB`: 2024-10-05; bbox -83.488, 35.325, -81.625, 36.238
- `20241005b_RGB`: 2024-10-05; bbox -82.625, 35.362, -82.425, 35.750
- `20241006a_RGB`: 2024-10-06; bbox -83.425, 35.087, -81.687, 35.825
- `20241006b_RGB`: 2024-10-06; bbox -82.938, 35.650, -82.562, 35.988
- `20241007a_RGB`: 2024-10-07; bbox -82.863, 35.225, -81.662, 36.138
- `20241008a_RGB`: 2024-10-08; bbox -82.438, 35.662, -80.362, 36.300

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
