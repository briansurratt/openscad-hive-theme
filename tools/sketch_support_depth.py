#!/usr/bin/env python3
"""3D views for docs/explore-support-filament.md: ideas B and C, which differ only in how
far the members reach in from the outer face, and all six supports in their final form. Needs numpy and Pillow."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from estimate_support_filament import C, DZ, FULL, PX, SIZES, TALL, measure, quarter, side_legs, side_today
from sketch_support_filament import INK, font

STEP = 2                                 # use every second sample across, every one up
BODY = np.array([98, 158, 140])
GONE = np.array([240, 150, 60])          # plastic that B has and C doesn't
CUT = (208, 74, 52)


def whole(depth, side=side_legs, H=TALL, L=FULL, D=FULL, pegs=False, **kw):
    v, _ = quarter(side, L, D, H, kw=dict(depth=depth, **kw) if side is side_legs else {})
    v = v[:, ::STEP, ::STEP]
    if pegs:
        x, y = ((np.arange(n) * STEP + .5) * PX - C["PEG_INSET"] for n in (v.shape[2], v.shape[1]))
        z = (np.arange(round(C["PEG_H"] / DZ)) + .5) * DZ
        r, straight = C["PEG_D"] / 2, C["PEG_H"] - C["PEG_D"] / 2
        rz = np.sqrt(np.maximum(r * r - np.maximum(z - straight, 0) ** 2, 0))
        v = np.concatenate([v, np.hypot(x[None], y[:, None])[None] < rz[:, None, None]])
    v = np.concatenate([v, v[:, :, ::-1]], 2)
    return np.concatenate([v, v[:, ::-1]], 1)


def iso(v, gone=None, k=5.0):
    """Seen from above, front left. Painter's method on the exposed cell faces."""
    p, h = PX * STEP, DZ
    solid = v if gone is None else v | gone
    pad = np.pad(solid, 1)
    core = pad[1:-1, 1:-1, 1:-1]
    faces = [(core & ~pad[2:, 1:-1, 1:-1], 1.18), (core & ~pad[1:-1, :-2, 1:-1], .86), (core & ~pad[1:-1, 1:-1, :-2], .62)]
    a, tilt = np.radians(35), np.radians(33)
    D, L = solid.shape[1] * p, solid.shape[2] * p
    W, H = int(k * (L * np.cos(a) + D * np.sin(a))) + 20, int(k * ((L * np.sin(a) + D * np.cos(a)) * np.sin(tilt) + len(v) * DZ * np.cos(tilt))) + 20
    img = np.full((H * W, 3), 255, np.uint8)
    pts, cols, deps = [], [], []
    for m, shade in faces:
        z, y, x = np.where(m)
        c = np.where((gone[z, y, x] if gone is not None else np.zeros(len(z), bool))[:, None], GONE, BODY) * shade
        X, Y, Z = x * p, y * p, z * h
        u = X * np.cos(a) - Y * np.sin(a) + D * np.sin(a)
        far = X * np.sin(a) + Y * np.cos(a)
        w = far * np.sin(tilt) + Z * np.cos(tilt)
        pts.append((H - 10 - (w * k).astype(int)) * W + 5 + (u * k).astype(int))
        cols.append(np.minimum(c, 255).astype(np.uint8))
        deps.append(far * np.cos(tilt) - Z * np.sin(tilt))
    pts, cols, deps = map(np.concatenate, (pts, cols, deps))
    o = np.argsort(-deps, kind="stable")
    pts, cols = pts[o], cols[o]
    # a 2 x 2 splat closes the gaps between samples
    big = np.stack([pts, pts + 1, pts + W, pts + W + 1], 1).ravel()
    img[big] = np.repeat(cols, 4, 0)     # later (nearer) samples win
    return Image.fromarray(img.reshape(H, W, 3))


def plan(v, gone=None, k=5.0):
    n = v.shape[1]
    top = np.where(v.any(0), v.shape[0] - np.argmax(v[::-1], 0), 0) / v.shape[0]
    img = np.full((n, n, 3), 255.0)
    on = top > 0
    img[on] = BODY * (.62 + .5 * top[on])[:, None]
    if gone is not None:
        g = gone.any(0) & ~on
        img[g] = GONE
    side = round(FULL * k)
    return Image.fromarray(np.minimum(img, 255).astype(np.uint8)[::-1]).resize((side, side), Image.LANCZOS)


def arrow(dr, x, y0, y1, text):
    dr.line([x, y0, x, y1], fill=CUT, width=5)
    for y in (y0, y1):
        dr.line([x - 14, y, x + 14, y], fill=CUT, width=5)
    dr.text((x - 60, y1 + 14), text, fill=CUT, font=font(32, True))


if __name__ == "__main__":
    b, c = whole(12.7), whole(8.0)
    gone = b & ~c
    k = 5.0
    cols = [("B: every member 12.7mm deep", b, None, 12.7), ("C: members 8mm deep", c, None, 8.0),
            ("What C removes from B (orange)", c, gone, None)]
    isos = [iso(v, g) for _, v, g, _ in cols]
    plans = [plan(v, g) for _, v, g, _ in cols]
    cw, gap = isos[0].width, 60
    im = Image.new("RGB", (gap + 3 * (cw + gap), 230 + isos[0].height + 100 + plans[0].height + 30), "white")
    dr = ImageDraw.Draw(im)
    dr.text((gap, 30), "Tall 6x6 support: ideas B and C, to scale", fill=INK, font=font(46, True))
    y2 = 180 + isos[0].height + 100
    for i, (name, *_, d) in enumerate(cols):
        x = gap + i * (cw + gap)
        dr.text((x, 115), name, fill=INK, font=font(36, True))
        im.paste(isos[i], (x, 180))
        dr.text((x, y2 - 55), "Seen from above", fill=INK, font=font(30))
        px = x + (cw - plans[i].width) // 2
        im.paste(plans[i], (px, y2))
        if d:
            bottom = y2 + plans[i].height
            arrow(dr, px + plans[i].width / 2 - 60, bottom - d * k, bottom, f"{d:g}mm")
    im.save(Path(__file__).parent.parent / "docs/images/explore-support-filament/depth-views.png")

    # Every support in its final form (decisions 131 to 133)
    parts = [(n, L, D, H, iso(whole(12.7, H=H, L=L, D=D, pegs=True, post="beside"))) for n, L, D, H in SIZES]
    cw = max(p[-1].width for p in parts)
    rows = [parts[:3], parts[3:]]
    hs = [max(p[-1].height for p in r) for r in rows]
    im = Image.new("RGB", (gap + 3 * (cw + gap), 130 + sum(hs) + 2 * 170), "white")
    dr = ImageDraw.Draw(im)
    dr.text((gap, 30), "All six supports, final form, 12.7mm deep throughout, to scale", fill=INK, font=font(46, True))
    y = 130
    for r, h in zip(rows, hs):
        for i, (n, L, D, H, pic) in enumerate(r):
            x = gap + i * (cw + gap)
            now = measure((n, side_today, L, D, H, {}))["g15"]
            new = measure((n, side_legs, L, D, H, dict(post="beside")))["g15"]
            im.paste(pic, (x + (cw - pic.width) // 2, y + h - pic.height))
            dr.text((x, y + h + 16), n[0].upper() + n[1:], fill=INK, font=font(38, True))
            dr.text((x, y + h + 66), f"about {new:.0f} g, was {now:.0f} g ({new / now - 1:+.0%})", fill=INK, font=font(32))
        y += h + 170
    im.save(Path(__file__).parent.parent / "docs/images/explore-support-filament/final-supports.png")
