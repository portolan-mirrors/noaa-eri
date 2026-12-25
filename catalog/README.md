# NOAA Emergency Response Imagery

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/catalog.json) · [Source repository](https://github.com/portolan-mirrors/noaa-eri) · [Report a problem](https://github.com/portolan-mirrors/noaa-eri/issues) · [Hosting repository](https://source.coop/portolan-mirrors/noaa-eri)

NOAA's National Geodetic Survey flies aerial imagery after hurricanes, floods, tornadoes and other
disasters, mostly in the United States and its territories, and publishes it as map tiles. Some events
reach beyond: Hurricane Melissa (2025) covers Jamaica and Hurricane Dorian (2019) the Bahamas, and each
collection's README says where its tiles are: a count of tiles per first-level division, each tile assigned to the division its footprint overlaps most in the
[Natural Earth](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/) 1:10m admin-1 boundaries (public domain); tiles that overlap none (water, or shore beyond that outline) are counted as off the 1:10m coastline. In NOAA's words on the
[Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/): "In order to support NOAA's
homeland security and emergency response requirements, the National Geodetic Survey Remote Sensing
Division (NGS/RSD) has the capability to acquire and rapidly disseminate a variety of
spatially-referenced datasets to federal, state, and local government agencies, as well as the general
public." The same page names "the Emerge/Applanix Digital Sensor System (DSS)" among the cameras used.
NOAA's viewer pages put the ground sample distance of recent events at "15 - 30 cm"
([Hurricane Helene viewer](https://storms.ngs.noaa.gov/storms/helene/index.html)). Besides the event
folders, the bucket holds one `Pre_Event` folder per year from 2022 to 2026, imagery that NOAA files
under no event.

This catalog is a Portolan mirror of that archive. It holds one STAC collection per event, grouped by
year, with one item per tile and a stac-geoparquet index (`items.parquet`) per event. The tiles stay in
NOAA's public bucket `s3://noaa-eri-pds` (us-east-1) and are linked in place: nothing is copied. Each
event with map-projected tiles also has a small overview mosaic built from the tiles' internal overviews. The
[agent guide](AGENTS.md) explains how to query it.

## Events

<!-- assemble:events:begin -->
| Year | Event | Dates | Tiles | Size | COG tiles |
|---|---|---|---:|---:|---:|
| 2005 | [Hurricane Katrina (2005)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2005/hurricane-katrina-2005/collection.json) | 2005-08-30 to 2005-09-08 | 1,990 | 13.8 GB | 1,990 |
| 2006 | [Tropical Storm Ernesto (2006)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2006/tropical-storm-ernesto-2006/collection.json) | 2006-09-02 to 2006-09-03 | 1,087 | 6.6 GB | 1,087 |
| 2007 | [Hurricane Humberto (2007)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2007/hurricane-humberto-2007/collection.json) | 2007-09-15 to 2007-09-16 | 1,584 | 5.7 GB | 1,584 |
| 2008 | [Hurricane Gustav (2008)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-gustav-2008/collection.json) | 2008-09-03 to 2008-09-07 | 882 | 4.3 GB | 882 |
| 2008 | [Hurricane Ike (2008)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2008/hurricane-ike-2008/collection.json) | 2008-09-14 to 2008-09-17 | 2,773 | 17.2 GB | 2,773 |
| 2009 | [2009 Nor'easter](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2009/noreaster-2009/collection.json) | 2009-11-15 to 2009-11-16 | 1,133 | 7.8 GB | 1,133 |
| 2011 | [2011 Joplin Tornado](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2011/joplin-tornado-2011/collection.json) | 2011-05-24 to 2011-05-26 | 61 | 2.1 GB | 61 |
| 2011 | [Hurricane Irene (2011)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2011/hurricane-irene-2011/collection.json) | 2011-08-28 to 2011-08-31 | 415 | 4.4 GB | 415 |
| 2012 | [Hurricane Isaac (2012)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-isaac-2012/collection.json) | 2012-08-31 to 2012-09-03 | 1,606 | 20.5 GB | 1,606 |
| 2012 | [Hurricane Sandy (2012)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2012/hurricane-sandy-2012/collection.json) | 2012-10-31 to 2012-11-06 | 2,563 | 41.2 GB | 2,563 |
| 2014 | [Hurricane Arthur (2014)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2014/hurricane-arthur-2014/collection.json) | 2014-07-02 to 2014-07-04 | 1,177 | 18.3 GB | 1,177 |
| 2015 | [2015 Illinois Tornadoes](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/illinois-tornadoes-2015/collection.json) | 2015-04-11 to 2015-04-11 | 171 | 9.2 GB | 171 |
| 2015 | [2015 Midwest Flood](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2015/midwest-flood-2015/collection.json) | 2016-01-03 to 2016-01-18 | 4,923 | 26.1 GB | 4,923 |
| 2016 | [2016 Louisiana Flooding](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/louisiana-flooding-2016/collection.json) | 2016-08-14 to 2016-08-18 | 2,644 | 41.7 GB | 2,644 |
| 2016 | [Hurricane Matthew (2016)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2016/hurricane-matthew-2016/collection.json) | 2016-10-07 to 2016-10-16 | 6,222 | 124.1 GB | 6,222 |
| 2017 | [Hurricane Harvey (2017)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-harvey-2017/collection.json) | 2017-08-27 to 2017-09-03 | 3,729 | 73.2 GB | 3,729 |
| 2017 | [Hurricane Irma (2017)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-irma-2017/collection.json) | 2017-09-11 to 2017-09-18 | 1,530 | 111.2 GB | 1,530 |
| 2017 | [Hurricane Maria (2017)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-maria-2017/collection.json) | 2017-09-22 to 2017-09-26 | 590 | 36.9 GB | 590 |
| 2017 | [Hurricane Nate (2017)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2017/hurricane-nate-2017/collection.json) | 2017-10-10 to 2017-10-10 | 276 | 11.1 GB | 276 |
| 2018 | [Tropical Storm Gordon (2018)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/tropical-storm-gordon-2018/collection.json) | 2018-09-06 to 2018-09-07 | 374 | 3.2 GB | 374 |
| 2018 | [Hurricane Florence (2018)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-florence-2018/collection.json) | 2018-09-15 to 2018-09-22 | 2,663 | 129.4 GB | 2,663 |
| 2018 | [Hurricane Michael (2018)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2018/hurricane-michael-2018/collection.json) | 2018-10-11 to 2018-10-14 | 2,685 | 67.0 GB | 2,685 |
| 2019 | [Hurricane Barry (2019)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-barry-2019/collection.json) | 2019-07-16 to 2019-07-19 | 671 | 8.3 GB | 671 |
| 2019 | [Hurricane Dorian (2019)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2019/hurricane-dorian-2019/collection.json) | 2019-09-04 to 2019-09-20 | 3,754 | 85.3 GB | 3,754 |
| 2020 | [2020 Nashville Tornado](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/nashville-tornado-2020/collection.json) | 2020-03-07 to 2020-03-07 | 163 | 7.1 GB | 163 |
| 2020 | [Hurricane Laura (2020)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-laura-2020/collection.json) | 2020-08-27 to 2020-08-31 | 2,362 | 61.5 GB | 2,362 |
| 2020 | [Hurricane Sally (2020)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-sally-2020/collection.json) | 2020-09-18 to 2020-09-21 | 1,948 | 40.3 GB | 1,948 |
| 2020 | [Hurricane Delta (2020)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-delta-2020/collection.json) | 2020-10-10 to 2020-10-11 | 1,233 | 35.0 GB | 1,233 |
| 2020 | [Hurricane Zeta (2020)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2020/hurricane-zeta-2020/collection.json) | 2020-10-29 to 2020-10-30 | 1,856 | 43.4 GB | 1,856 |
| 2021 | [Hurricane Henri (2021)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-henri-2021/collection.json) | 2021-08-23 to 2021-08-24 | 1,194 | 149.6 GB | 1,194 |
| 2021 | [Hurricane Ida (2021)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2021/hurricane-ida-2021/collection.json) | 2021-08-30 to 2021-09-02 | 3,953 | 703.2 GB | 3,953 |
| 2022 | [2022 pre-event baseline imagery](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/pre-event-2022/collection.json) | 2022-01-01 to 2022-01-01 | 24,566 | 714.8 GB | 24,566 |
| 2022 | [Hurricane Ian (2022)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-ian-2022/collection.json) | 2022-09-29 to 2022-10-03 | 13,737 | 1.16 TB | 13,737 |
| 2022 | [Hurricane Nicole (2022)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2022/hurricane-nicole-2022/collection.json) | 2022-11-12 to 2022-11-15 | 2,232 | 489.7 GB | 2,232 |
| 2023 | [2023 pre-event baseline imagery](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/pre-event-2023/collection.json) | 2023-01-01 to 2023-01-01 | 39,432 | 1.55 TB | 39,432 |
| 2023 | [2023 California](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/california-2023/collection.json) | 2023-01-23 to 2023-02-06 | 15,012 | 864.1 GB | 15,012 |
| 2023 | [Hurricane Idalia (2023)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-idalia-2023/collection.json) | 2023-08-31 to 2023-09-02 | 3,876 | 689.8 GB | 3,876 |
| 2023 | [Hurricane Lee (2023)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2023/hurricane-lee-2023/collection.json) | 2023-09-17 to 2023-09-17 | 3,744 | 251.0 GB | 3,744 |
| 2024 | [2024 pre-event baseline imagery](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/pre-event-2024/collection.json) | 2024-03-19 to 2024-04-14 | 10,844 | 453.8 GB | 10,844 |
| 2024 | [Hurricane Debby (2024)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-debby-2024/collection.json) | 2024-08-07 to 2024-08-12 | 1,753 | 426.5 GB | 1,753 |
| 2024 | [Hurricane Francine (2024)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-francine-2024/collection.json) | 2024-09-13 to 2024-09-17 | 869 | 232.2 GB | 869 |
| 2024 | [Hurricane Helene (2024)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-helene-2024/collection.json) | 2024-09-27 to 2024-10-08 | 9,576 | 2.70 TB | 9,576 |
| 2024 | [Hurricane Milton (2024)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-milton-2024/collection.json) | 2024-10-11 to 2024-10-14 | 5,954 | 960.6 GB | 5,954 |
| 2025 | [2025 pre-event baseline imagery](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/pre-event-2025/collection.json) | 2025-01-01 to 2025-01-01 | 18,737 | 927.6 GB | 18,737 |
| 2025 | [2025 California Fires](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/california-fires-2025/collection.json) | 2025-01-28 to 2025-01-28 | 256 | 293.1 GB | 256 |
| 2025 | [2025 Midwest Flood](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/midwest-flood-2025/collection.json) | 2025-04-10 to 2025-04-13 | 4,083 | 697.0 GB | 4,083 |
| 2025 | [2025 Texas Flood](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/texas-flood-2025/collection.json) | 2025-07-10 to 2025-07-22 | 5,768 | 1.76 TB | 5,768 |
| 2025 | [Hurricane Erin (2025)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-erin-2025/collection.json) | 2025-08-22 to 2025-08-23 | 1,125 | 313.9 GB | 1,125 |
| 2025 | [Hurricane Melissa (2025)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2025/hurricane-melissa-2025/collection.json) | 2025-10-31 to 2025-11-06 | 3,344 | 861.9 GB | 3,344 |
| 2026 | [2026 pre-event baseline imagery](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/pre-event-2026/collection.json) | 2026-01-01 to 2026-01-01 | 39,151 | 1.92 TB | 39,151 |
| 2026 | [2026 Midwest Flood](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/midwest-flood-2026/collection.json) | 2026-01-29 to 2026-02-01 | 5,520 | 462.5 GB | 5,520 |
| 2026 | [Hurricane Isaias (2026)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/2026/hurricane-isaias-2026/collection.json) | 2026-10-10 to 2026-10-13 | 5,599 | 494.6 GB | 5,599 |
| | **52 events** | | **273,390** | **20.13 TB** | |
<!-- assemble:events:end -->

The table is regenerated from the item indexes on every sync. A COG tile is a file GDAL's
cloud-optimized GeoTIFF validator accepts.

## Use cases and limits

- Used for: seeing damage at the scale of single buildings after a disaster, and comparing it with
  earlier imagery of the same place. AWS describes uses after recent storms in
  [Open data helps recovery in the aftermath of devastating weather events](https://aws.amazon.com/blogs/publicsector/open-data-helps-recovery-aftermath-devastating-weather-events/),
  which the AWS registry entry lists under "Usage Examples".
- Not suited to: survey-grade measurement. NOAA's viewer pages state: "The data provided on this site is
  for informational and planning purposes only. Absolutely no accuracy or completeness guarantee is
  implied or intended." NOAA publishes no positional accuracy figure for these tiles.
- Coverage follows where NOAA flew. An area outside the flight lines is missing, not undamaged.
- Formats changed over the years: the tiles of 2005 to 2020 are JPEG-compressed, and several events of
  2006 to 2011 declare no CRS. Hurricane Arthur (2014) and parts of Hurricane Matthew and the 2016
  Louisiana flooding are oblique photos with no geotransform. Every tile passes GDAL's cloud-optimized
  GeoTIFF check. Each collection's README lists the quirks that apply to it.

## Access

Every tile of Hurricane Helene (2024) from its published index, by flight:

```sql
SELECT "eri:flight" AS flight, count(*) AS tiles,
       round(sum(assets.image."file:size") / 1e12, 2) AS tb
FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-helene-2024/items.parquet')
GROUP BY 1 ORDER BY 1;
```

It returns 20 flights, from `20240927a_RGB` to `20241008a_RGB`, with the 9,576 tiles the events table
lists; the weekly docs check runs this claim check:

```sql
-- claim check: Helene has 9,576 tiles from 20 flights
SELECT count(*) FROM read_parquet('https://data.source.coop/portolan-mirrors/noaa-eri/2024/hurricane-helene-2024/items.parquet')
HAVING count(*) <> 9576 OR count(DISTINCT "eri:flight") <> 20;
```

Each event's index is at `<year>/<event-id>/items.parquet` under
`https://data.source.coop/portolan-mirrors/noaa-eri/`. The [agent guide](AGENTS.md) shows how to query
every event at once and how to open a tile.

## License

U.S. federal government work, in the public domain in the United States
([usa.gov](https://www.usa.gov/government-copyright)). NOAA's terms on the
[Registry of Open Data on AWS](https://registry.opendata.aws/noaa-eri/) say the data "are open to the
public and can be used as desired". NOAA requests attribution for unaltered data, and asks that no one
state or imply NOAA endorsement or present modified data as original NOAA data. The STAC `license` is
`other`, with links to these terms.

## Provenance

Produced by the NOAA National Geodetic Survey, Remote Sensing Division
([program page](https://www.ngs.noaa.gov/RSD/erp.shtml), [viewers](https://storms.ngs.noaa.gov/)).
This catalog is a mirror, not NOAA's publication. It is built from the bucket listing, the GeoTIFF
header of every tile, and NOAA's own stac-geoparquet index
(`https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet`), which supplies the dates. A scheduled
job checks the bucket daily and adds new events and flights; see the
[source repository](https://github.com/portolan-mirrors/noaa-eri).

Contact: nissim@radiant.earth, or open an [issue](https://github.com/portolan-mirrors/noaa-eri/issues).
