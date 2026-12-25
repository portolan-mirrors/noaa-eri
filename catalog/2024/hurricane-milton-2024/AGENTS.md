# Agent guide: Hurricane Milton (2024)

What is specific to this event. The catalog's [AGENTS.md](../../AGENTS.md) covers the columns, join
keys, catalog-wide quirks and how to open a tile.

Index: `https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/items.parquet` (NOAA folder `s3://noaa-eri-pds/2024_Hurricane_Milton/`).

## Flights (`"eri:flight"`): dates and bounding box (west, south, east, north)

- `20241011a_RGB`: 2024-10-11; bbox -82.813, 27.150, -82.412, 27.663
- `20241011b_RGB`: 2024-10-11; bbox -82.513, 26.650, -82.150, 27.200
- `20241011c_RGB`: 2024-10-11; bbox -82.725, 27.150, -82.450, 27.488
- `20241011d_RGB`: 2024-10-11; bbox -82.888, 27.625, -82.612, 28.263
- `20241012a_RGB`: 2024-10-12; bbox -82.300, 26.062, -81.712, 26.788
- `20241012b_RGB`: 2024-10-12; bbox -82.100, 26.337, -81.812, 26.925
- `20241012c_RGB`: 2024-10-12; bbox -82.800, 27.675, -82.550, 28.088
- `20241013a_RGB`: 2024-10-13; bbox -82.288, 26.462, -81.787, 27.050
- `20241013b_RGB`: 2024-10-13; bbox -82.350, 26.850, -82.125, 27.113
- `20241013c_RGB`: 2024-10-13; bbox -81.300, 29.225, -81.012, 29.688
- `20241013d_RGB`: 2024-10-13; bbox -81.125, 28.525, -80.537, 29.300
- `20241014a_RGB`: 2024-10-14; bbox -82.913, 27.487, -82.350, 28.113
- `20241014b_RGB`: 2024-10-14; bbox -82.400, 27.837, -80.500, 28.613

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
