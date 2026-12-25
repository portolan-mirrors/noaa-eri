<!-- ops-sync:begin — synced from portolan-sdi/portolan-ops. Edit there, not here. -->
# Portolan agent norms

All agents MUST read this document before starting work, with no exceptions, ever. (Claude Code does not read `AGENTS.md` but imports this file via a one-line `CLAUDE.md`.) Most of this content is synced downstream from `portolan-ops`. Put repo-specific instructions in `AGENTS.md`, never in `CLAUDE.md`, which the sync overwrites.

## Ground rules

Before you start work, read [norms/repos.md](https://github.com/portolan-sdi/portolan-ops/blob/main/norms/repos.md). Also read each norm the task touches: [norms/ci.md](https://github.com/portolan-sdi/portolan-ops/blob/main/norms/ci.md) for a workflow or CI change, [norms/prose.md](https://github.com/portolan-sdi/portolan-ops/blob/main/norms/prose.md) for prose you publish, and [norms/docs.md](https://github.com/portolan-sdi/portolan-ops/blob/main/norms/docs.md) for docs. The [policies](https://github.com/portolan-sdi/portolan-ops/blob/main/policies/) cover contribution, conduct, AI use, and security. Read the policy a task touches. Report a vulnerability as [SECURITY.md](https://github.com/portolan-sdi/portolan-ops/blob/main/policies/SECURITY.md) says.

The [portolan-spec](https://github.com/portolan-sdi/portolan-spec) repo is the absolute ground truth for the Portolan spec. All other tools are downstream of it.

Before documenting any command, flag, or API, verify that it exists.

Use conventional commits always.

All tickets and PRs MUST follow the [templates](https://github.com/portolan-sdi/portolan-ops/blob/main/templates/).

GitHub applies issue forms only in the web UI. With `gh issue create`, write each form field as a `### <field label>` heading, in the form's order. Include each field the selected form requires. When the form has a Priority field, give one of `P0` to `P3` from the [priority rubric](https://github.com/portolan-sdi/portolan-ops/blob/main/norms/repos.md#priority). Pass the form's type label with `--label`, and pass the body with `--body-file`.

## Org-wide facts

The canonical homepage is <https://www.portolan-sdi.org/>.

Community discussion happens in the [Portolan Google Group](https://groups.google.com/g/portolan) and the [Portolan channel](https://cloudnativegeo.slack.com/archives/C0A1JBH9529) in Cloud-Native Geo Slack. Planning happens in [org-level GitHub projects](https://github.com/orgs/portolan-sdi/projects/1).

Files between `ops-sync` markers are synced from [portolan-ops](https://github.com/portolan-sdi/portolan-ops). They are overwritten on every sync run. To change one, edit it in portolan-ops.

One canonical home per fact. If a value like a color, URL, or policy line exists in portolan-ops, link to it rather than copying it.
<!-- ops-sync:end -->

## This Repository

The git-backed Portolan mirror of NOAA Emergency Response Imagery (`s3://noaa-eri-pds`, us-east-1,
public), published to `s3://portolan-mirrors/noaa-eri` and served at
<https://data.source.coop/portolan-mirrors/noaa-eri/catalog.json>. Request:
[portolan-data#167](https://github.com/portolan-sdi/portolan-data/issues/167). Contact:
nissim@radiant.earth.

The tiles (about 20 TB) are never copied. Items link them in place. `catalog/` is the published
catalog, and nothing outside it is published (`tools/publish.py` walks only `publish_dir`). Never
commit Parquet, COG or item JSON: the tools generate them.

### What is tracked and what is generated

| Path | Tracked | Made by |
|---|---|---|
| `catalog/catalog.json`, `catalog/README.md`, `catalog/AGENTS.md` | yes | hand-written; `tools/assemble.py` owns the root's child links, navigation links, `updated` and the table between the `assemble:events` markers |
| `catalog/<year>/catalog.json`, `README.md`, `AGENTS.md` | yes | `tools/assemble.py` |
| `catalog/<year>/<event>/collection.json`, `README.md`, `AGENTS.md` | yes | `tools/assemble.py` with `tools/docs_gen.py` |
| `catalog/<year>/<event>/thumbnail.png` | yes | `tools/thumbnail.py` |
| `catalog/<year>/<event>/<flight>/...` (flight and cell catalogs, item JSON) | no | `tools/assemble.py` |
| `catalog/<year>/<event>/items.parquet`, `overview.tif` | no | `tools/assemble.py`, `tools/overview.py` |
| `tools/events.json` | yes | hand-edited: title, kind, viewer URL and the quotes measured from each viewer page |
| `work/` (listing, probes, checksums, item tables, overviews) | no | the tools below |

Edit the tools, not their output. Every claim in a published README or AGENTS.md is quoted from a
source (the AWS registry entry, NOAA's viewer pages) or computed from the items.

### Rebuild

```bash
uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python tools/list_bucket.py            # anonymous listing, ~3 min
.venv/bin/python tools/probe.py --workers 24     # GeoTIFF header of every tile; slow from one machine
.venv/bin/python tools/hash_assets.py --budget-gb 300   # sha256 of tiles; 20 TB in all
curl -so work/upstream/noaa_eri_stac.parquet https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet
.venv/bin/python tools/build_items.py            # work/items/<event>.parquet, ~40 s
.venv/bin/python tools/overview.py --workers 32  # work/overviews/<event>.tif, ~1 h for all events
.venv/bin/python tools/thumbnail.py              # catalog/<year>/<event>/thumbnail.png
.venv/bin/python tools/assemble.py               # the tree, ~2 min, about 470,000 files
.venv/bin/python tests/test_tools.py             # offline tests of the bucket tools
.venv/bin/python tests/test_items_index.py       # every collection has a matching items.parquet
python3 tests/run_all.py                         # the gates (rashid, stac-node-validator, links)
```

`backfill.yml` runs `probe.py` or `hash_assets.py` over 32 shards on GitHub-hosted runners, for a
first build. Download its artifacts into `work/probe/` or `work/checksums/`. To check the tracked
files against the published catalog without the work data, run
`tools/assemble.py --from-published`, which downloads each event's published `items.parquet`, and
then `git diff`.

### Decisions

- One collection per NOAA event folder, under one catalog per year. Collection ids are the folder
  name with the year moved to the end (`2024_Hurricane_Helene` is `hurricane-helene-2024`), because
  a collection id must start with a letter.
- Below each collection: one catalog per flight folder, then grid-cell catalogs so that no catalog
  lists 20 or more items (PTL-CAT-001). Each event uses the coarsest grid from 1/4 to 1/256 degree
  that achieves this.
- A tile is a GeoTIFF at `<event>/<flight>/<stem>.tif` whose stem is not the flight name. This
  rule reproduces NOAA's own index exactly and excludes `raw/`, `ortho-cogs/` and per-flight mosaics.
- `2005_Hurricane_Wilma` is excluded (`exclude` in `tools/events.json`): its GeoTIFFs carry no
  georeferencing, and NOAA's index omits them.
- Dates come from NOAA's index (`eri:date_source` noaa-index), else from the flight folder name.
- Tiles with a UTM geotransform and no CRS keep `proj:code` null; `eri:crs_inferred` holds the NAD83
  UTM zone that places the tile on NOAA's footprint. Oblique photos keep NOAA's bbox and
  `eri:georeferencing` none, and get no `visual` role.
- `file:checksum` is a sha256 multihash computed by streaming each tile with `If-Match` on the listed
  ETag. NOAA's ETags are mostly multipart and are not checksums.
- The overview per event is built from the tiles' internal overviews, so it reads kilobytes per tile.
  Hurricane Arthur (2014) has only oblique photos and so no overview; its thumbnail draws the
  footprints instead.

### Sync

`sync.yml` runs daily: see [README.md](README.md#how-this-mirror-stays-current) and
`tools/sync.py`. The state is in the bucket under `sync/` (`listing.parquet`, `probe.parquet`,
`checksums.parquet`) and is uploaded by `tools/publish_state.py` only after the catalog publish
succeeded. If a sync fails after publishing, rerun the commit job from the run page. Never edit the
state files by hand; delete one to make the next run redo its work.

### Publishing by hand

```bash
eval "$(~/.cargo/bin/source-coop creds --format env)"
env -u AWS_PROFILE .venv/bin/python tools/publish.py --via-proxy --confirm
env -u AWS_PROFILE .venv/bin/python tools/publish_state.py --via-proxy --confirm   # after the catalog
```
