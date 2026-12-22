#!/usr/bin/env python3
"""Numbers behind docs/explore-pins-and-clips.md: how much plastic a clip slot and an accent
pin hole each need around them, the smallest pieces that can carry them, and the filament in
a plain facade at different depths. Needs numpy only.

    python3 tools/compare_pins_clips.py [Pin.stl]
"""
import re
import sys
from pathlib import Path

import numpy as np

# Dimensions come from core/standard.scad; only plain numbers and products are needed.
C = {}
for name, expr in re.findall(r"^([A-Z_0-9]+)\s*=\s*([^;]+);",
                             (Path(__file__).parent.parent / "core/standard.scad").read_text(), re.M):
    try:
        C[name] = eval(expr, {}, C)
    except (NameError, SyntaxError):
        pass

SKIN, FIT = C["MIN_FEATURE"], C["FIT_CLEARANCE"]
# The reference pin, measured on Pin.stl (decisions 134 to 136).
PIN_D, PIN_L, PIN_H, PIN_SPLIT_W, PIN_SPLIT_D = 3.77, 7.39, 3.19, 0.98, 2.9
PIN_HOLE_D = PIN_D + 2 * FIT             # clearance per side, as for the clip and the pegs
PIN_HOLE_DEPTH = PIN_L / 2 + FIT
ADAPTER_PITCH = 8                        # between the two pins that stand in for one clip

# Half outlines seen from above: (depth into the part, half width).
SLOT = [(0, C["SLOT_MOUTH_W"] / 2), (C["SLOT_MOUTH_D"], C["SLOT_MOUTH_W"] / 2),
        (C["SLOT_MOUTH_D"], C["SLOT_TAPER_W"] / 2), (C["SLOT_NECK_D"], C["SLOT_NECK_W"] / 2),
        (C["SLOT_D"], C["SLOT_NECK_W"] / 2)]                      # the detent is left out
HOLE = [(0, PIN_HOLE_D / 2), (PIN_HOLE_DEPTH, PIN_HOLE_D / 2)]


def envelope(outline, height):
    """Smallest block (across, deep, high) with SKIN of plastic around the pocket."""
    return 2 * max(w for _, w in outline) + 2 * SKIN, outline[-1][0] + SKIN, height + 2 * SKIN


def edge_points(outline, step=0.05):
    out = []
    pts = outline + [(outline[-1][0], 0)]
    for (d0, w0), (d1, w1) in zip(pts, pts[1:]):
        n = max(2, int(np.hypot(d1 - d0, w1 - w0) / step))
        t = np.linspace(0, 1, n)
        out.append(np.stack([d0 + (d1 - d0) * t, w0 + (w1 - w0) * t], 1))
    p = np.concatenate(out)
    return np.concatenate([p, p * [1, -1]])


def pocket_gap(outline, size, corner):
    """Plastic between two pockets at the same height, centred on faces of a square piece:
    on two faces that share a corner, or on opposite faces. Negative when they overlap."""
    if not corner:
        return size - 2 * outline[-1][0]
    p = edge_points(outline)
    a = np.stack([size / 2 + p[:, 1], p[:, 0]], 1)
    b = a[:, ::-1]
    half = np.interp(a[:, 0], *zip(*outline), right=-1)            # is a inside pocket b?
    if (np.abs(a[:, 1] - size / 2) < half).any():
        return -1.0
    return min(np.hypot(*(b - q).T).min() for q in a)


def smallest_square(outline, corner=True):
    return next(s for s in np.arange(5, 60, 0.1) if pocket_gap(outline, s, corner) >= SKIN
                and s >= envelope(outline, 0)[0])


# --- Filament ------------------------------------------------------------------------------
PX, DZ, WALL_PX, TOP_N, BOTTOM_N, DENSITY = 0.2, 0.2, 4, 5, 3, 1.24


def erode(m, n):
    for _ in range(n):
        m = np.pad(m, ((0, 0), (1, 1), (1, 1)))
        m = m[:, 1:-1, 1:-1] & m[:, 2:, 1:-1] & m[:, :-2, 1:-1] & m[:, 1:-1, 2:] & m[:, 1:-1, :-2]
    return m


def facade_grams(L, h, depth, joint, infill=0.15, top=False, ends=True, flat=False):
    """Plain facade printed upright: 2 walls, 5 top and 3 bottom layers, sparse infill.
    joint "clip" has today's slots; "pin" has two holes in place of each slot. top adds a
    joint into the walkway tile's edge slots, ends=False leaves out the end joints and
    flat=True prints it lying on its back."""
    H = h + C["TILE_T"]
    m = np.ones((round(H / DZ), round(depth / PX), round(L / PX)), bool)
    z = (np.arange(m.shape[0]) + .5) * DZ
    y = (np.arange(m.shape[1]) + .5) * PX                          # from the back
    x = (np.arange(m.shape[2]) + .5) * PX
    tall = h > C["SUPPORT_H_LOW"]
    rows = [C["SLOT_ROW_LOW"]] + ([h - C["SLOT_ROW_TOP_DROP"]] if tall else [])
    if top:
        rows.append(h + C["SLOT_ROW_TILE"])
    inset = C["END_SLOT_INSET"] if tall else C["END_SLOT_INSET_LOW"]
    end_rows = [inset, H - inset] if ends else []
    o, sh = (SLOT, C["SLOT_H"]) if joint == "clip" else (HOLE, PIN_HOLE_D)
    offs = [0] if joint == "clip" else [-ADAPTER_PITCH / 2, ADAPTER_PITCH / 2]
    hw_y = np.interp(y, *zip(*o), right=-1)
    ex = np.minimum(x, L - x)
    hw_x = np.interp(ex, *zip(*o), right=-1)
    for off in offs:
        for r in rows:
            for s in np.arange(C["SLOT_FIRST"], L, C["SLOT_PITCH"]):
                m[np.abs(z - r) < sh / 2] &= ~(np.abs(x[None] - s - off) < hw_y[:, None])
        for e in end_rows:
            m &= ~((np.abs(z - e - off)[:, None] < hw_x[None])[:, None, :]
                   & (np.abs(y - depth / 2) < sh / 2)[None, :, None])
    if flat:
        m = m.transpose(1, 0, 2)                                   # both grids are 0.2mm
    inner = erode(m, WALL_PX)
    covered = np.ones_like(m)
    for k in range(1, TOP_N + 1):
        covered &= np.concatenate([m[k:], np.zeros_like(m[:k])])
    for k in range(1, BOTTOM_N + 1):
        covered &= np.concatenate([np.zeros_like(m[:k]), m[:-k]])
    sparse = (inner & covered).sum()
    return (m.sum() - sparse * (1 - infill)) * PX * PX * DZ * DENSITY / 1000


# --- Strength ------------------------------------------------------------------------------
def section_area(stl, y):
    """Area of the pin across its long axis (Y) at a distance y from its end."""
    d = np.frombuffer(Path(stl).read_bytes()[84:], np.dtype([("f", "<f4", (4, 3)), ("a", "<u2")]))
    t = d["f"][:, 1:].astype(float)
    t = t[:, :, np.argsort(np.ptp(t.reshape(-1, 3), axis=0))]       # long axis last
    y += t[..., 2].min() + 1e-4
    area = 0.0
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    for tri, nn in zip(t, n):
        s = tri[:, 2] - y
        if (s > 0).all() or (s < 0).all():
            continue
        p = [tri[i] + (tri[j] - tri[i]) * s[i] / (s[i] - s[j]) for i, j in ((0, 1), (1, 2), (2, 0))
             if s[i] * s[j] < 0]
        if len(p) == 2:
            (x0, z0), (x1, z1) = p[0][:2], p[1][:2]
            c = (x0 * z1 - x1 * z0) / 2
            # keep the outline's direction consistent with the outward normal
            area += c if (z1 - z0) * nn[0] - (x1 - x0) * nn[1] > 0 else -c
    return abs(area)


def snap_strain(bump, scale=1.0):
    """Bending strain at a prong's root while it passes a bump: 1.5 t d / l^2, a plain
    cantilever. Pessimistic for a prong this short, since its root gives as well."""
    t = (PIN_D - PIN_SPLIT_W) / 2 * scale
    reach = (PIN_SPLIT_D - 0.6) * scale                            # split root to end chamfer
    return 1.5 * t * max(0, bump - FIT) / reach ** 2


if __name__ == "__main__":
    for n, o, h in (("clip slot", SLOT, C["SLOT_H"]), ("pin hole", HOLE, PIN_HOLE_D)):
        w, d, z = envelope(o, h)
        print(f"{n}: across {w:.1f}, deep {d:.1f}, high {z:.1f};"
              f" square with pockets on four faces from {smallest_square(o):.1f};"
              f" on two opposite faces from {max(smallest_square(o, False), w):.1f}")
    for s in (15, 19.05, 25.4, 38.1):
        print(f"  {s} square: gap clip {pocket_gap(SLOT, s, True):.2f}, pin {pocket_gap(HOLE, s, True):.2f}")
    for h, hn in ((C["SUPPORT_H_TALL"], "tall"), (C["SUPPORT_H_LOW"], "low")):
        for L, ln in ((C["MODULE"], "full"), (C["HALF"], "half")):
            g = [facade_grams(L, h, d, j) for d, j in ((15, "clip"), (12.6, "clip"), (15, "pin"), (8, "pin"))]
            print(f"facade {hn} {ln}: " + ", ".join(f"{n} {v:.0f} g ({v / g[0] - 1:+.0%})" for n, v in
                  zip(("clip 15", "clip 12.6", "pin 15", "pin 8"), g)))
    options = (("today", 15, "clip", {}), ("clip 12.6 + top", 12.6, "clip", dict(top=True)),
               ("pin 8 + top", 8, "pin", dict(top=True)), ("pin 6 + top, no ends", 6, "pin", dict(top=True, ends=False)),
               ("pin 8 + top, flat", 8, "pin", dict(top=True, flat=True)), ("today, flat", 15, "clip", dict(flat=True)))
    for h, hn in ((C["SUPPORT_H_LOW"], "low"), (C["SUPPORT_H_TALL"], "tall")):
        for infill in (0.05, 0.10, 0.15):
            g = [facade_grams(C["MODULE"], h, d, j, infill, **k) for _, d, j, k in options]
            print(f"{hn} full at {infill:.0%} infill: "
                  + ", ".join(f"{o[0]} {v:.1f} g ({v / g[0] - 1:+.0%})" for o, v in zip(options, g)))
    clip_t = C["SLOT_H"] - 2 * FIT
    print(f"clip section at the joint {(C['SLOT_MOUTH_W'] - 2 * FIT) * clip_t:.1f} mm2,"
          f" at the neck {(C['SLOT_DETENT_W'] - 2 * FIT) * clip_t:.1f} mm2")
    if len(sys.argv) > 1:
        for y in (PIN_L / 2, 2.1, 2.7):
            print(f"pin section {y:.2f} from its end: {section_area(sys.argv[1], y):.1f} mm2")
    for b, k in ((0.5, 1), (0.3, 1), (0.25, 1), (0.5, 1.5), (0.5, 2)):
        print(f"bump {b} at scale {k}: prong strain {snap_strain(b, k):.1%}")
