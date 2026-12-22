#!/usr/bin/env python3
"""Estimate the filament in each support, today and for the ideas in
docs/explore-support-filament.md. Needs numpy only.

A support is four sides; each side is a depth map: how far the plastic reaches in from
the outer face at (s along the side, z up). A quarter of the part is sampled on a
0.145 x 0.145 x 0.2 mm grid (supports are symmetric) and "sliced": walls, solid top and
bottom layers, sparse infill. It is an estimate for comparing shapes, not a slicer.

    python3 tools/estimate_support_filament.py [old_support_tall_full.stl]
"""
import re
import sys
from concurrent.futures import ProcessPoolExecutor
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
T, TALL, LOW, FULL, HALF = (C[k] for k in "FRAME_T SUPPORT_H_TALL SUPPORT_H_LOW MODULE HALF".split())

PX, DZ, WALL_PX = 0.145, 0.2, 6          # 6 px = 0.87 mm = two walls (0.42 + 0.45)
DENSITY = 1.24                          # PLA, g/cm3
SKIN = C["MIN_FEATURE"]
PAD_HW = C["SLOT_MOUTH_W"] / 2 + 2.4     # half width of a clip pad
PAD_H = C["SLOT_ROW_LOW"] + C["SLOT_H"] / 2 + SKIN   # 8.7: ring height that still covers a slot


def bar(s, z, a, b, w):
    """Mask of a bar of width w from a to b."""
    d = np.subtract(b, a)
    n = np.hypot(*d)
    along = ((s - a[0]) * d[0] + (z - a[1]) * d[1]) / n
    across = np.abs((s - a[0]) * d[1] - (z - a[1]) * d[0]) / n
    return (along >= 0) & (along <= n) & (across <= w / 2)


def side_today(s, z, L, H, braces=True):
    top, tl = H - C["TOP_H"], min(C["TOP_LEN"], L / 2)
    m = (z < C["RING_H"]) | (s < T) | ((s < tl) & (z > top - 1e-5))
    if top - C["RING_H"] > T:
        m |= (s < tl) & (z > top - (tl - s))
        if braces:
            r = C["RING_H"] / 2
            dz = H - C["TOP_H"] / 2 - r
            m |= bar(s, z, (L / 2, r), (max(T / 2, L / 2 - dz), r + min(dz, L / 2 - T / 2)), C["BRACE_W"])
    return np.where(m, T, 0.0)


def side_legs(s, z, L, H, depth=T, leg=6.0, post=None):
    """Clip pads only where the slots are. On a 6" side a leaning leg carries each top pad
    from the bottom centre; on a 3" side the top bar is a pointed 45 degree arch.
    post="under" stands a straight post under each top pad instead of the leaning leg;
    post="beside" moves it next to the slots, so it runs solid to the table (the final design, decisions 131 to 133)."""
    c = C["SLOT_FIRST"]
    pad = np.abs(s - c) < PAD_HW
    out = np.where(z < PAD_H, np.where(pad, T, depth), 0.0)
    out[np.broadcast_to(s < T, out.shape)] = T
    if H == LOW:                                       # ring and four posts
        if post == "beside" and L > HALF:              # and one mid-side (decision 132)
            out[np.broadcast_to(np.abs(s - L / 2) < T / 2, out.shape)] = T
        return out
    zp = H - PAD_H                                     # underside of the top pads
    near = s < c + PAD_HW
    if L > HALF and post == "beside":
        a = c + C["SLOT_MOUTH_W"] / 2 + SKIN           # post's near face, one skin off the slot
        m = (s < a + leg) & (z > zp - 1e-5)
        mid = (T + a) / 2
        m |= (s < a) & (z > zp - np.abs(s - mid))      # pointed arch from corner post to post
        m |= (s >= a) & (s < a + leg)
    elif L > HALF:
        m = near & (z > zp - 1e-5)
        m |= near & (z > zp - (c - PAD_HW - s)) & (s < c - PAD_HW)      # small gusset to the post
        m |= (z <= zp) & (z > zp - (PAD_HW - leg / 2) + np.maximum(np.abs(s - c) - leg / 2, 0)) \
            & pad                                                      # 45 degree flare
        if post == "under":
            m |= np.abs(s - c) < leg / 2
        foot, top = np.array([L / 2, PAD_H / 2]), np.array([c, zp - (PAD_HW - leg / 2)])
        if post is None:
            m |= bar(s, z, foot, top + (top - foot) * 0.05, leg)           # leg, run on into the flare
    else:
        m = z > zp - (c - s)
    inner = np.where(pad, np.clip(depth + z - (zp - (T - depth)), depth, T), depth)
    return np.maximum(out, np.where(m, inner, 0.0))


def side_panel(s, z, L, H, t=1.6):
    """A thin closed wall with pads and posts."""
    c = C["SLOT_FIRST"]
    pad = np.abs(s - c) < PAD_HW
    ramp = np.clip(t + z - (H - PAD_H - (T - t)), t, T)
    out = np.where(pad, np.where(z < PAD_H, T, ramp), t)
    out[np.broadcast_to(s < T, out.shape)] = T
    return out


def slot_half(v):
    pts = [(0, 14.0), (2.0, 14.0), (2.0001, 13.5), (4.1, 10.5), (5.0, 10.0), (5.9, 10.0), (5.9001, 10.5), (10.43, 10.5)]
    return np.where(v < C["SLOT_D"], np.interp(v, *zip(*pts)) / 2, 0)


def quarter(side, L, D, H, sockets=True, kw={}):
    nx, ny, nz = round(L / 2 / PX), round(D / 2 / PX), round(H / DZ)
    # heights such as 12.7 land exactly on a layer centre, so nudge z off them
    x, y, z = (np.arange(nx) + .5) * PX, (np.arange(ny) + .5) * PX, (np.arange(nz) + .5) * DZ - 1e-6
    front = side(x[None], z[:, None], L, H, **kw)
    left = side(y[None], z[:, None], D, H, **kw)
    v = (y[None, :, None] < front[:, None, :]) | (x[None, None, :] < left[:, :, None])
    slotmask = np.zeros((ny, nx), bool)
    slotmask |= np.abs(x[None] - C["SLOT_FIRST"]) < slot_half(y)[:, None]
    slotmask |= np.abs(y[:, None] - C["SLOT_FIRST"]) < slot_half(x)[None]
    rows = [C["SLOT_ROW_LOW"]] + ([H - C["SLOT_ROW_TOP_DROP"]] if H == TALL else [])
    slotz = np.zeros(nz, bool)
    for r in rows:
        slotz |= np.abs(z - r) < C["SLOT_H"] / 2
    v[slotz] &= ~slotmask
    if sockets:
        rr = np.hypot(x[None] - C["PEG_INSET"], y[:, None] - C["PEG_INSET"])
        R, h = C["HOLE_D"] / 2, C["HOLE_DEPTH"]
        for k in np.where(z < h + R)[0]:
            v[k] &= rr > (R if z[k] < h else R - (z[k] - h))
    return v, slotmask


def disc(r):
    n = int(r)
    return [(i, j) for i in range(-n, n + 1) for j in range(-n, n + 1) if 0 < i * i + j * j <= r * r]


def grow(m, r):
    """Dilate a layer by r px; mirrored at the symmetry planes. The rim of the disc is
    enough for distances, plus the inner points for thin features."""
    n = int(r)
    p = np.pad(np.pad(m, ((0, n), (0, n)), mode="symmetric"), ((n, 0), (n, 0)))
    return p, n


def dilate(m, r, outside=False):
    n = int(r)
    p = np.pad(np.pad(m, ((0, n), (0, n)), mode="symmetric"), ((n, 0), (n, 0)), constant_values=outside)
    out = m.copy()
    h, w = m.shape
    for i, j in disc(r):
        out |= p[n + i:n + i + h, n + j:n + j + w]
    return out


def measure(job):
    name, side, L, D, H, kw = job
    return weigh(name, *quarter(side, L, D, H, kw=kw))


def weigh(name, v, slotmask):
    """Filament in a quarter of a part, sampled as v; ceilings under slotmask may bridge."""
    nz = len(v)
    cell = 4 * PX * PX * DZ / 1000                      # cm3 for the whole part
    pad = np.zeros((5,) + v.shape[1:], bool)
    e = np.concatenate([pad, v, pad])
    wall = solid = sparse = over = 0
    prev_key = None
    for k in range(nz):
        a = v[k]
        core = np.logical_and.reduce(e[k + 2:k + 11])   # 3 layers below, 5 above
        if prev_key is None or not np.array_equal(a, prev_key):
            inner, prev_key = ~dilate(~a, WALL_PX + .5, True), a
        wall += np.count_nonzero(a & ~inner)
        solid += np.count_nonzero(inner & ~core)
        sparse += np.count_nonzero(inner & core)
        if k > 1 and not np.array_equal(a, v[k - 2]):   # over two layers, 3.3 px = 50 degrees
            over += np.count_nonzero(a & ~dilate(v[k - 2], 3.3) & ~dilate(slotmask, 3.3))
    g = lambda infill: (wall + solid + infill * sparse) * cell * DENSITY
    return dict(name=name, volume=v.sum() * cell, g15=g(.15), g8=g(.08), wall=wall * cell * DENSITY,
                solid=solid * cell * DENSITY, sparse=.15 * sparse * cell * DENSITY,
                over=over * 4 * PX * PX)


SIZES = [("tall 6x6", FULL, FULL, TALL), ("tall 3x6", HALF, FULL, TALL), ("tall 3x3", HALF, HALF, TALL),
         ("low 6x6", FULL, FULL, LOW), ("low 3x6", HALF, FULL, LOW), ("low 3x3", HALF, HALF, LOW)]
IDEAS = [("today", side_today, {}), ("A no braces", side_today, dict(braces=False)),
         ("B legs, 12.7 deep", side_legs, {}), ("C legs, 8 deep", side_legs, dict(depth=8.0)),
         ("C2 posts under, 8 deep", side_legs, dict(depth=8.0, post="under")),
         ("C3 posts beside, 8 deep", side_legs, dict(depth=8.0, post="beside")),
         ("Final: posts beside, 12.7 deep", side_legs, dict(post="beside")),
         ("D 1.6 panel", side_panel, {})]


def stl_volume(path):
    raw = Path(path).read_bytes()
    if raw[:5] == b"solid" and b"vertex" in raw[:500]:
        t = np.array(re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", raw), float).reshape(-1, 3, 3)
    else:
        t = np.frombuffer(raw, np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]), offset=84)["v"].reshape(-1, 3, 3).astype(float)
    return np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6000


if __name__ == "__main__":
    if len(sys.argv) > 1:
        v, _ = quarter(side_today, FULL, FULL, TALL, sockets=False)
        print(f"check, tall 6x6 without sockets or pegs: {v.sum() * 4 * PX * PX * DZ / 1000:.1f} cm3; "
              f"STL with pegs: {stl_volume(sys.argv[1]):.1f} cm3")
    jobs = [(f"{i} | {n}", f, L, D, H, kw) for n, L, D, H in SIZES for i, f, kw in IDEAS]
    with ProcessPoolExecutor() as ex:
        rows = list(ex.map(measure, jobs))
    print("idea | size | solid volume cm3 | grams at 15% | grams at 8% | walls g | top/bottom g | infill g | overhang mm2")
    base = {}
    for r in rows:
        size = r["name"].split(" | ")[1]
        base.setdefault(size, r["g15"])
        print(f"{r['name']} | {r['volume']:.0f} | {r['g15']:.0f} ({r['g15'] / base[size] - 1:+.0%}) | {r['g8']:.0f} | "
              f"{r['wall']:.0f} | {r['solid']:.0f} | {r['sparse']:.0f} | {r['over']:.1f}")
