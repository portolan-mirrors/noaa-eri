#!/usr/bin/env python3
"""Offline tests of the pixel rules in tools/overview.py and tools/thumbnail.py.

Run: .venv/bin/python tests/test_render.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import overview  # noqa: E402
import thumbnail  # noqa: E402

failures: list[str] = []


def check(cond: bool, what: str) -> None:
    print(("ok    " if cond else "FAIL  ") + what)
    if not cond:
        failures.append(what)


def main() -> int:
    # A 2 x 2 tile: one black collar pixel, three image pixels, one of them
    # masked out by GDAL.
    rgb = np.array([[[0, 9], [9, 9]]] * 3, dtype="uint8")
    mask = np.array([[255, 255], [0, 255]], dtype="uint8")
    a = overview.tile_alpha(rgb, mask, False, "internal")
    check(a.tolist() == [[0, 255], [0, 255]], "internal mask: black is fill, and the mask still applies")
    a = overview.tile_alpha(rgb, np.full((2, 2), 255, "uint8"), True, "none")
    check(a.tolist() == [[0, 255], [255, 255]], "no mask (all valid): only pure black is fill")
    a = overview.tile_alpha(rgb, mask, False, "alpha")
    check(a.tolist() == [[255, 255], [0, 255]], "alpha or nodata: GDAL's mask as is, black kept")

    import rasterio
    tr = [0.5, 0.1, 100.0, 0.2, -0.4, 50.0]  # rotated, unequal pixel sizes
    full = rasterio.Affine(*tr)
    small = overview.downsampled_transform(tr, (400, 300), 100, 50)  # 3x across, 8x down
    ok = all(np.allclose(small * (col, row), full * (col * 3, row * 8)) for col, row in [(0, 0), (100, 0), (0, 50),
                                                                                       (100, 50), (37, 11)])
    check(ok, "a downsampled transform puts each pixel corner where the full-resolution one is")

    m = np.zeros((9, 9), bool)
    m[4, 4] = True
    d = thumbnail.dilate(m, 2)
    check(int(d.sum()) == 13 and d[4, 2] and d[2, 4] and not d[2, 2], "dilate grows a diamond of radius r")

    h, w = 100, 100
    rgba = np.zeros((4, h, w), "uint8")
    rgba[:3, 50, 10:90] = 200
    rgba[3, 50, 10:90] = 255
    out, cover = thumbnail.composite(rgba, lambda: np.full((3, h, w), 240, "uint8"))
    halo = thumbnail.dilate(rgba[3] > 0, thumbnail.HALO_PX)
    check(out is not None and abs(cover - halo.mean()) < 1e-9 and cover > (rgba[3] > 0).mean(),
          "the gate counts imagery and halo")
    check(out[:, 50, 50].tolist() == [200, 200, 200], "opaque imagery is drawn over the halo")
    check(out[:, 48, 50].tolist() == list(thumbnail.FOOTPRINT_RGB), "the halo is orange around the imagery")
    check(out[:, 5, 5].tolist() == [240, 240, 240], "the basemap shows elsewhere")
    blank = np.zeros((4, h, w), "uint8")
    called = []
    out, cover = thumbnail.composite(blank, lambda: called.append(1) or np.zeros((3, h, w), "uint8"))
    check(out is None and cover == 0 and not called, "a blank frame fails gate 1 without fetching a basemap")
    # stretch(): per band over the opaque pixels, alpha and transparent pixels untouched.
    rng = np.random.default_rng(0)
    c = np.zeros((4, 20, 20), "uint8")
    c[0] = rng.integers(40, 60, (20, 20))
    c[1] = rng.integers(100, 110, (20, 20))
    c[2] = rng.integers(10, 200, (20, 20))
    c[3, :, :10] = 255
    c[:3, :, 10:] = 7
    before = c.copy()
    overview.stretch(c)
    opaque = c[3] > 0
    check((c[3] == before[3]).all(), "stretch leaves alpha unchanged")
    check((c[:3][:, ~opaque] == 7).all(), "stretch leaves transparent pixels unchanged")
    check(all(c[b][opaque].min() == 1 and c[b][opaque].max() == 255 for b in range(3)),
          "each band's opaque values span 1 to 255")
    order_kept = all((np.diff(c[b][opaque][np.argsort(before[b][opaque], kind="stable")].astype(int))
                      >= 0).all() for b in range(3))
    check(order_kept, "stretch keeps each band's order")
    c2 = before.copy()
    c2[:3, :, 10:] = 250
    overview.stretch(c2)
    check((c2[:3][:, opaque] == c[:3][:, opaque]).all(), "transparent pixels do not move the stretch")
    for name, canvas in (("an all-transparent canvas", np.full((4, 5, 5), 9, "uint8") * [[[1]], [[1]], [[1]], [[0]]]),
                         ("a constant band", np.stack([np.full((5, 5), 80)] * 3 + [np.full((5, 5), 255)]))):
        canvas = canvas.astype("uint8")
        copy = canvas.copy()
        overview.stretch(canvas)
        check((canvas == copy).all(), f"stretch leaves {name} unchanged")
    if failures:
        print(f"\n{len(failures)} failed")
        return 1
    print("\nall render tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
