# Portolan Conformance

Conformance means passing [rashid](https://github.com/portolan-sdi/rashid),
not claiming to conform, so it runs in CI:

```bash
python3 tests/test_conformance.py
```

That gate fails on any error-severity finding whose rule is not listed below.
The list starts empty and it must never grow without a row here. A known
deviation with an issue number is a debt someone can pay off. A silently
widened allow-list is a false claim about what this catalog conforms to.

## The rashid version floor

The gate needs rashid `>=0.5.2,<0.6.0`. It reads `rashid --version` and fails
outside that range. It also fails when rashid is absent, and prints the install
command. A skip would report a green run for a catalog that no validator read.

The floor is 0.5.2, reviewed with its bundled Portolan v0.3.0 rules.
The CI install step uses the same range as the gate.

The upper bound stops an unreviewed 0.6 rule set from changing what this gate
means. Review the new rules before you raise the bounds.

`tests/test_stac_valid.py` checks STAC schemas and declared extensions with
`stac-node-validator`. Both validator gates fail when their tool is absent.

## Accepted deviations

No error is accepted: `ACCEPTED` in `tests/test_conformance.py` is empty.

## Known warnings

| Rule | Where | Why | Tracking |
|---|---|---|---|
| PTL-VIZ-007 | `2014/hurricane-arthur-2014/collection.json` | Every tile of Hurricane Arthur (2014) is an oblique photo with an identity geotransform and no CRS, so there is nothing to mosaic into an overview. The collection's thumbnail draws the footprints from NOAA's index instead. | Upstream: NOAA has published no map-projected version of these frames. |

`tools/sync.py` and the gates leave a tile's `file:checksum` out until `tools/hash_assets.py` has
read it. While a new event is being hashed, its items raise PTL-AST-003 warnings; the sync clears them
on later runs (300 GB per run by default).
