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
uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt 'rashid>=0.5.2,<0.6.0'
npm install --global stac-node-validator@2.0.0   # the versions CI uses (.github/workflows/ci.yml)
export PATH="$PWD/.venv/bin:$PATH"
python tools/list_bucket.py            # anonymous listing, ~3 min
python tools/probe.py --workers 24     # GeoTIFF header of every tile; slow from one machine
python tools/hash_assets.py --budget-gb 300   # sha256 of up to 300 GB of tiles, see below
mkdir -p work/upstream
curl -fsSo work/upstream/noaa_eri_stac.parquet https://noaa-eri-pds.s3.amazonaws.com/noaa_eri_stac.parquet
python tools/build_items.py            # work/items/<event>.parquet, ~40 s
python tools/overview.py --workers 32  # work/overviews/<event>.tif, ~1 h for all events
python tools/thumbnail.py              # catalog/<year>/<event>/thumbnail.png
python tools/assemble.py               # the tree, ~2 min, about 470,000 files
python tests/run_all.py                # every gate: tool tests, index, links, publish, STAC, rashid
```

`probe.py` and `hash_assets.py` exit 3 when they stop at a time or byte budget with work left; run
them again to resume. All 20.13 TB take many runs from one machine: for a first build, run
`backfill.yml`, which runs `probe.py` or `hash_assets.py` over 32 shards on GitHub-hosted runners,
and download its artifacts into `work/probe/` or `work/checksums/`. A build with tiles left unhashed
publishes them without `file:checksum`. To check the tracked files against the published catalog
without the work data, run `python tools/assemble.py --from-published --strict`, which checks the
published root's events and every published collection.json against the committed ones and rebuilds
the tree from the published indexes, and then `git status --untracked-files=all catalog/`. Without
`--strict` (as CI runs on pull requests) it checks only that each publication is whole.

### Decisions

- One collection per NOAA event folder, under one catalog per year. Collection ids are the folder
  name with the year moved to the end (`2024_Hurricane_Helene` is `hurricane-helene-2024`), because
  a collection id must start with a letter.
- Below each collection: one catalog per flight folder, then grid-cell catalogs so that no cell
  lists 20 or more items (PTL-CAT-001 counts non-catalog children only). Each event uses the coarsest grid from 1/4 to 1/256 degree
  that achieves this.
- A tile is a GeoTIFF at `<event>/<flight>/<stem>.tif` whose stem is not the flight name. This
  rule reproduces NOAA's own index exactly and excludes `raw/`, `ortho-cogs/` and per-flight mosaics.
- `2005_Hurricane_Wilma` is excluded (`exclude` in `tools/events.json`): its GeoTIFFs carry no
  georeferencing, and NOAA's index omits them.
- Dates come from NOAA's index (`eri:date_source` noaa-index), else from the flight folder name.
- Tiles with a UTM geotransform and no CRS keep `proj:code` null; `eri:crs_inferred` holds the NAD83
  UTM zone that places the tile on NOAA's footprint. Oblique photos keep NOAA's bbox and
  `eri:georeferencing` none, and get no `visual` role. A tile with no footprint (no CRS and none in
  NOAA's index), and a tile with no date, is left out and counted in `work/items/report.json`
  (none is, as of this build).
- An event with a tile not yet probed, or with no usable tile at all, is not built, and the sync
  publishes nothing that run (keeping its probe and checksum progress), so an unprobed tile never
  makes a published event lose tiles or links.
- `file:checksum` is a sha256 multihash computed by streaming each tile with `If-Match` on the listed
  ETag. NOAA's ETags are mostly multipart and are not checksums.
- The overview per event is built from the tiles' internal overviews, so it reads kilobytes per tile.
  Hurricane Arthur (2014) has only oblique photos and so no overview; its thumbnail draws the
  footprints instead.

### Sync

`sync.yml` runs daily: see [README.md](README.md#how-this-mirror-stays-current) and
`tools/sync.py`. The state is in the bucket under `sync/` (`listing.parquet`, `probe.parquet`,
`checksums.parquet`, `events.json`, each run's under `sync/runs/<n>-<run>/`, named by the manifest
`sync/state.json`) and is uploaded by `tools/publish_state.py` in the state job,
only after the publish and the commit succeeded. A failure anywhere before that leaves the old
state, so the next scheduled run redoes the work. A run's pending mark is also a claim on the
catalog: until its state job finishes, no other run may publish. A workflow run's claim lapses
after 6 hours (GitHub stops the job after 330 minutes); a by-hand claim never lapses. To retry at
once, rerun the failed jobs of that run (same run id, so its claim is its own); a new run within
the 6 hours is refused. To take over a dead run's claim, publish by hand (below) with
`--take-over` added to the `--mark-pending` command: the claim then belongs to your by-hand run,
and the rest of the sequence completes it. To remove an event
NOAA has taken down, set `"exclude": true` for it in `tools/events.json` and delete its directory in
a pull request. Never edit the
state files by hand. To make the next run redo some work, start it by hand with `force`. Never delete
`sync/state.json`: it orders the runs' state uploads, and without it every upload is refused.

### Publishing by hand

After a full rebuild, write the sync state from the same `work/`, mark the publish pending, publish
the catalog, commit, and only then upload the state, as the workflow does:

```bash
(
  set -euo pipefail   # a failed step stops the rest: never upload state for an unpublished catalog
  .venv/bin/python tools/sync.py --compact-state-only   # work/sync/ from this build's work/
  # Source Coop credentials last about an hour and a full publish takes longer: use a
  # credential_process profile, which boto3 refreshes, not exported keys.
  # Nothing inherited may win over it: no exported keys, no other profile or credentials file.
  unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN AWS_DEFAULT_PROFILE \
        AWS_WEB_IDENTITY_TOKEN_FILE AWS_ROLE_ARN AWS_ROLE_SESSION_NAME
  export AWS_CONFIG_FILE="$PWD/work/aws-source-coop.config" AWS_SHARED_CREDENTIALS_FILE=/dev/null AWS_PROFILE=source-coop
  printf '[profile source-coop]\ncredential_process = "%s" creds\n' ~/.cargo/bin/source-coop > "$AWS_CONFIG_FILE"
  .venv/bin/python tools/publish_state.py --via-proxy --confirm --mark-pending  # --init the first time
  .venv/bin/python tools/publish.py --via-proxy --confirm
  git add catalog
  git diff --cached --quiet || git commit -m "chore(catalog): publish by hand"
  git push
  .venv/bin/python tools/publish_state.py --via-proxy --confirm
)
```
