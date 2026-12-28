#!/usr/bin/env python3
"""The pin-only system of docs/explore-pins-and-clips.md, section 3: its dimensions, the
filament in each part against today's, and 3D views. Needs numpy, and Pillow for the views.

    python3 tools/estimate_pin_system.py [OUT_DIR]
"""
import sys
from pathlib import Path

import numpy as np

import estimate_support_filament as sup
from compare_pins_clips import C, DZ, HOLE, PIN_HOLE_D, PIN_HOLE_DEPTH, PIN_L, PX, SKIN, SLOT, facade_grams, filament

FULL, HALF, TALL, LOW, TILE_T = (C[k] for k in "MODULE HALF SUPPORT_H_TALL SUPPORT_H_LOW TILE_T".split())
# Proposed dimensions
COL_FIRST, COL_PITCH = 0.75 * C["GRID"], 1.5 * C["GRID"]           # pin columns
ROW = 4.0                                                          # bottom row above the table
BODY = 8.0                                                         # facade depth
DEPTH = 8.0                                                        # support members, front to back
RING = 8.0                                                         # bottom ring height
POST = 11.0                                                        # corner post: peg socket plus a skin
assert POST >= C["PEG_INSET"] + C["HOLE_D"] / 2 + SKIN
MID = 12.7                                                         # middle post width (decision 132)
RAIL = 4.0                                                         # top rail at the point of an arch


def columns(L):
    return np.arange(COL_FIRST, L, COL_PITCH)


def side_pin(s, z, L, H):
    """Depth map of one side: ring, posts and, on tall supports, pointed 45 degree arches."""
    out = np.where(z < RING, DEPTH, 0.0) + 0 * s
    far = HALF - MID / 2 if L > HALF else L - POST                 # the bay's other edge
    m = np.broadcast_to(s < POST, out.shape).copy()
    if L > HALF:
        m |= s > far
    if H == TALL:
        m |= z > H - RAIL - np.maximum(0, np.abs(s - (POST + far) / 2))
    out[m] = DEPTH
    out[np.broadcast_to(s < POST, out.shape)] = POST
    return out


def quarter_pin(L, D, H):
    nx, ny, nz = round(L / 2 / sup.PX), round(D / 2 / sup.PX), round(H / sup.DZ)
    x, y, z = (np.arange(nx) + .5) * sup.PX, (np.arange(ny) + .5) * sup.PX, (np.arange(nz) + .5) * sup.DZ - 1e-6
    v = (y[None, :, None] < side_pin(x[None], z[:, None], L, H)[:, None, :]) \
        | (x[None, None, :] < side_pin(y[None], z[:, None], D, H)[:, :, None])
    mask = np.zeros((ny, nx), bool)
    r = PIN_HOLE_D / 2
    for k in range(nz):
        half = np.sqrt(max(0, r * r - (z[k] - ROW) ** 2))
        for c in columns(L):
            v[k] &= ~((np.abs(x[None] - c) < half) & (y[:, None] < PIN_HOLE_DEPTH))
            mask |= (np.abs(x[None] - c) < r) & (y[:, None] < PIN_HOLE_DEPTH)
        for c in columns(D):
            v[k] &= ~((np.abs(y[:, None] - c) < half) & (x[None] < PIN_HOLE_DEPTH))
            mask |= (np.abs(y[:, None] - c) < r) & (x[None] < PIN_HOLE_DEPTH)
    rr = np.hypot(x[None] - C["PEG_INSET"], y[:, None] - C["PEG_INSET"])
    R, h = C["HOLE_D"] / 2, C["HOLE_DEPTH"]
    for k in np.where(z < h + R)[0]:
        v[k] &= rr > (R if z[k] < h else R - (z[k] - h))
    return v, mask


def facade_pin(L, h, depth=BODY, tile=TILE_T, ends=True):
    """Voxels (z, y from the back, x) of a plain facade with pin holes."""
    H = h + tile
    m = np.ones((round(H / DZ), round(depth / PX), round(L / PX)), bool)
    z, y, x = ((np.arange(n) + .5) * p for n, p in zip(m.shape, (DZ, PX, PX)))
    r = PIN_HOLE_D / 2
    for row in (ROW, h + tile / 2):
        for c in columns(L):
            m &= ~((np.hypot(z[:, None] - row, x[None] - c) < r)[:, None] & (y < PIN_HOLE_DEPTH)[None, :, None])
    if ends:
        for row in END_ROWS[h]:
            m &= ~((np.hypot(z[:, None] - row, y[None] - depth / 2) < r)[:, :, None]
                   & (np.minimum(x, L - x) < PIN_HOLE_DEPTH)[None, None])
    return m


# Four end holes: at a corner post one facade uses the 1st and 3rd, the other the 2nd and 4th.
END_ROWS = {LOW: (6, 15, 24, 33), TALL: (12, 34, 56, 78)}


def tile_mask(L, D, t, joint):
    """Voxels (y, z, x) of a tile printed on edge, without the paving grooves."""
    m = np.ones((round(D / DZ), round(t / PX), round(L / PX)), bool)
    y, z, x = ((np.arange(n) + .5) * p for n, p in zip(m.shape, (DZ, PX, PX)))
    o = SLOT if joint == "clip" else HOLE
    cols = (lambda n: np.arange(C["SLOT_FIRST"], n, C["SLOT_PITCH"])) if joint == "clip" else columns
    for i in range(m.shape[1]):
        dz = abs(z[i] - t / 2)
        r = PIN_HOLE_D / 2
        scale = float(dz < C["SLOT_H"] / 2) if joint == "clip" else np.sqrt(max(0, r * r - dz * dz)) / r
        if scale:
            for c in cols(L):
                m[:, i] &= ~(np.abs(x[None] - c) < scale * np.interp(np.minimum(y, D - y), *zip(*o), right=-1)[:, None])
            for c in cols(D):
                m[:, i] &= ~(np.abs(y[:, None] - c) < scale * np.interp(np.minimum(x, L - x), *zip(*o), right=-1)[None])
    return m


def weights(infill):
    pick = lambda g: g["wall"] + g["solid"] + g["sparse"] / .15 * infill
    out = {}
    for name, L, D, H in sup.SIZES:
        now = sup.measure(("", sup.side_today, L, D, H, {}))
        light = sup.measure(("", sup.side_legs, L, D, H, dict(post="beside")))
        new = sup.weigh("", *quarter_pin(L, D, H))
        out["support " + name] = pick(now), pick(light), pick(new), new["over"]
    for hn, h in (("tall", TALL), ("low", LOW)):
        for ln, L in (("6", FULL), ("3", HALF)):
            out[f"facade {hn} {ln}"] = (facade_grams(L, h, 15, infill), None,
                                        filament(facade_pin(L, h), infill), 0)
            out[f"facade {hn} {ln}, 6 deep"] = (out[f"facade {hn} {ln}"][0], None,
                                                filament(facade_pin(L, h, 6, ends=False), infill), 0)
    now = filament(tile_mask(FULL, FULL, TILE_T, "clip"), infill)
    for t in (14, 10):
        out[f"tile 6x6, {t} thick"] = now, None, filament(tile_mask(FULL, FULL, t, "pin"), infill), 0
    return out


# --- 3D views ------------------------------------------------------------------------------
def views(out):
    from PIL import Image, ImageDraw
    import sketch_support_depth as d3
    from sketch_support_filament import INK, font
    p, q = d3.PX * d3.STEP, d3.DZ

    def whole(H):
        """A 6x6 support with its corner pegs, which locate the tile as they do today."""
        v = quarter_pin(FULL, FULL, H)[0][:, ::d3.STEP, ::d3.STEP]
        x, y = ((np.arange(n) + .5) * p - C["PEG_INSET"] for n in (v.shape[2], v.shape[1]))
        z = (np.arange(round(C["PEG_H"] / q)) + .5) * q
        r, straight = C["PEG_D"] / 2, C["PEG_H"] - C["PEG_D"] / 2
        rz = np.sqrt(np.maximum(r * r - np.maximum(z - straight, 0) ** 2, 0))
        v = np.concatenate([v, np.hypot(x[None], y[:, None])[None] < rz[:, None, None]])
        v = np.concatenate([v, v[:, :, ::-1]], 2)
        return np.concatenate([v, v[:, ::-1]], 1)

    def scene(H, gap_y, lift):
        s = whole(H)
        n = s.shape[1]
        fy, by = round(gap_y / p), round(BODY / p)
        z1 = round((H + lift) / q)
        v = np.zeros((z1 + round(TILE_T / q), n + fy + by, n), bool)
        pins = np.zeros_like(v)
        v[:len(s), fy + by:] = s
        v[z1:, fy + by:] = True
        f = round((H + TILE_T) / q)
        v[:f, :by] = True
        z, x = (np.arange(len(v)) + .5) * q, (np.arange(n) + .5) * p
        for row in (ROW, H + lift + TILE_T / 2):
            for c in columns(FULL):
                disc = np.hypot(z[:, None] - row, x[None] - c) < 1.9
                pins[:, fy + by - round(PIN_L / 2 / p):fy + by] |= disc[:, None]
        return d3.iso(v, pins, 4.0)

    ims = [("Low: 6 inch support, tile and one facade, pulled apart", scene(LOW, 75, 62)),
           ("Tall: 6 inch support, tile and one facade, pulled apart", scene(TALL, 120, 62))]
    w = sum(i.width for _, i in ims) + 180
    h = max(i.height for _, i in ims) + 190
    im = Image.new("RGB", (w, h), "white")
    dr = ImageDraw.Draw(im)
    dr.text((60, 30), "Pin-only block: pins (orange) hold the facade, corner pegs hold the tile", fill=INK, font=font(40, True))
    x = 60
    for name, i in ims:
        dr.text((x, 105), name, fill=INK, font=font(32))
        im.paste(i, (x, h - i.height - 20))
        x += i.width + 60
    im.save(Path(out) / "block.png")
    a = d3.iso(d3.whole(None, sup.side_today, pegs=True), k=4.0)
    b = d3.iso(whole(TALL), k=4.0)
    c = d3.iso(d3.whole(None, sup.side_today, LOW, pegs=True), k=4.0)
    e = d3.iso(whole(LOW), k=4.0)
    w, h = a.width, a.height + c.height
    im = Image.new("RGB", (2 * w + 180, h + 240), "white")
    dr = ImageDraw.Draw(im)
    for i, (name, t, l) in enumerate((("Today", a, c), ("Pin-only", b, e))):
        x = 60 + i * (w + 60)
        dr.text((x, 30), name, fill=INK, font=font(40, True))
        im.paste(t, (x, 100 + a.height - t.height))
        im.paste(l, (x, 180 + a.height))
    im.save(Path(out) / "supports.png")


if __name__ == "__main__":
    for infill in (.05, .15):
        w = weights(infill)
        print(f"grams at {infill:.0%} infill: today | lighter design of #79 | pin-only | overhang mm2")
        for k, (now, light, new, over) in w.items():
            print(f"  {k}: {now:.0f} | {'-' if light is None else f'{light:.0f}'} | {new:.0f} ({new / now - 1:+.0%}) | {over:.1f}")
        for hn in ("low", "tall"):
            t = [w[f"support {hn} 6x6"][i] + 4 * w[f"facade {hn} 6"][i] + w["tile 6x6, 14 thick"][i] for i in (0, 2)]
            u = w[f"support {hn} 6x6"][2] + 4 * w[f"facade {hn} 6"][2] + w["tile 6x6, 10 thick"][2]
            print(f"  {hn} block with four facades and a tile: {t[0]:.0f} -> {t[1]:.0f} ({t[1] / t[0] - 1:+.0%}); 10mm tile {u:.0f} ({u / t[0] - 1:+.0%})")
    if len(sys.argv) > 1:
        views(sys.argv[1])
