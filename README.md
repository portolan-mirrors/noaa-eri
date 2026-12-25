# NOAA Emergency Response Imagery (Portolan mirror)

The git-backed source of a [Portolan](https://www.portolan-sdi.org/) catalog of the imagery NOAA's
National Geodetic Survey flies after hurricanes, floods and tornadoes, in the public bucket
[`s3://noaa-eri-pds`](https://registry.opendata.aws/noaa-eri/) (us-east-1).

- Catalog: <https://data.source.coop/portolan-mirrors/noaa-eri/catalog.json>
- Browse: <https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/noaa-eri/catalog.json>
- Hosting: <https://source.coop/portolan-mirrors/noaa-eri>
- Request: [portolan-data#167](https://github.com/portolan-sdi/portolan-data/issues/167)

One collection per NOAA event folder, grouped by year, with one STAC item per orthorectified tile and
a stac-geoparquet index (`items.parquet`) per event. The tiles are never copied: every item links its
GeoTIFF in place in NOAA's bucket. Each event with map-projected tiles also has a small overview COG,
built from the tiles' internal overviews, and a thumbnail.

The catalog's own [README](catalog/README.md) and [agent guide](catalog/AGENTS.md) are what readers
see. This file and [AGENTS.md](AGENTS.md) are for maintainers.

## How this mirror stays current

A scheduled GitHub Actions workflow ([`sync.yml`](.github/workflows/sync.yml)) runs daily:

1. It lists NOAA's bucket anonymously and compares the listing, on (key, size, ETag), with the one
   the published catalog was built from. That listing, the GeoTIFF header of every tile and the
   sha256 of every hashed tile are kept in the mirror's bucket under `sync/`, outside the catalog.
2. With no new, replaced or removed object, no tile left to probe and no tile left to hash, it stops.
   Nothing is rebuilt, published or committed.
3. Otherwise it reads the header of each new tile, hashes up to 300 GB of unhashed tiles (the rest
   wait for the next run), and rebuilds every event's items in seconds. Overviews and thumbnails are
   rebuilt only for events whose set of tiles changed. A new NOAA event folder becomes a new
   collection and appears in its year catalog and the root table without any edit here. If a tile
   cannot be read yet, the run stops without publishing, and the next run continues. A tracked event
   whose folder leaves NOAA's bucket stops the sync, for a maintainer to remove by pull request.
4. It runs the same gates as CI on the rebuilt tree, publishes with `tools/publish.py` (which uploads
   only files whose bytes changed) and probes the published catalog.
5. A second job, with no cloud credentials, commits the tracked files the rebuild changed (the
   year and collection JSON, READMEs, AGENTS.md files and new thumbnails).
6. Only then does a third job advance the sync state, so a failure at any step leaves the old state
   and the next run does the work again. A failure opens or updates one "Scheduled sync failed"
   issue.

A push to `main` that changes the tools or the tracked metadata runs the same workflow with a forced
rebuild, so a merged change is published. Writes use the portolan-mirrors organization's OIDC role;
the repository holds no secrets.

## Rebuild by hand

See [AGENTS.md](AGENTS.md#rebuild).

## License and contact

The tooling in this repository is under the [LICENSE](LICENSE) file. The imagery and NOAA's metadata
are U.S. federal government works; see the catalog README's License section for NOAA's terms.
Maintainer: nissim@radiant.earth. Report problems in [issues](https://github.com/portolan-mirrors/noaa-eri/issues).
