#!/usr/bin/env python3
"""To-scale side views for docs/explore-support-filament.md, drawn from the same depth maps
the filament estimate uses. Needs numpy and Pillow."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from estimate_support_filament import (C, FULL, HALF, LOW, TALL, T, measure, side_legs, side_today, slot_half)

S = 5                                    # px per mm
INK, FULL_D, SLIM, SLOT = (30, 38, 36), (62, 112, 98), (150, 196, 180), (240, 176, 64)
COLS = [("Today", side_today, {}), ("A: no braces", side_today, dict(braces=False)),
        ("B: legs under the clips", side_legs, {}), ("C: B, with 8mm members", side_legs, dict(depth=8.0))]
ROWS = [('Tall, 6" side', "tall 6x6", FULL, TALL), ('Tall, 3" side', "tall 3x3", HALF, TALL), ('Low, 6" side', "low 6x6", FULL, LOW)]


def font(px, bold=False):
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf", px)


def elevation(side, L, H, kw):
    s, z = (np.arange(round(L * S)) + .5) / S, (np.arange(round(H * S)) + .5) / S - 1e-6
    d = side(np.minimum(s, L - s)[None], z[:, None], L, H, **kw)
    img = np.full(d.shape + (3,), 255, np.uint8)
    img[d > 0] = SLIM
    img[d >= T - .01] = FULL_D
    rows = [C["SLOT_ROW_LOW"]] + ([H - C["SLOT_ROW_TOP_DROP"]] if H == TALL else [])
    hw = slot_half(0.0)
    near = np.abs(np.minimum(s, L - s) - C["SLOT_FIRST"]) < hw
    for r in rows:
        img[np.ix_(np.abs(z - r) < C["SLOT_H"] / 2, near)] = SLOT
    return Image.fromarray(img[::-1])


if __name__ == "__main__":
    cw, gap, top = round(FULL * S), 70, 170
    rh = [round(H * S) + 130 for *_, H in ROWS]
    W, Ht = gap + len(COLS) * (cw + gap), top + sum(rh) + 70
    im = Image.new("RGB", (W, Ht), "white")
    dr = ImageDraw.Draw(im)
    dr.text((gap, 30), "Support side views, to scale", fill=INK, font=font(44, True))
    y = top
    for (label, size, L, H), h in zip(ROWS, rh):
        base = None
        for i, (name, f, kw) in enumerate(COLS):
            x = gap + i * (cw + gap)
            if y == top:
                dr.text((x, 105), name, fill=INK, font=font(34, True))
            g = measure((size, f, L, L, H, kw))["g15"]
            base = base or g
            im.paste(elevation(f, L, H, kw), (x, y))
            note = f"{label}: {size[-3:]} part {g:.0f} g" + (f" ({g / base - 1:+.0%})" if i else "")
            dr.text((x, y + round(H * S) + 14), note, fill=INK, font=font(26))
        y += h
    x = gap
    for col, text in [(FULL_D, "12.7mm deep"), (SLIM, "8mm deep"), (SLOT, "clip slot")]:
        dr.rectangle([x, Ht - 60, x + 34, Ht - 26], fill=col)
        dr.text((x + 46, Ht - 60), text, fill=INK, font=font(26))
        x += 320
    im.save(Path(__file__).parent.parent / "docs/images/explore-support-filament/side-views.png")

    # Tall 6" side of idea C: leaning legs against straight posts
    opts = [("Diagonal legs", {}), ("Posts under the clips", dict(post="under")), ("Posts beside the clips", dict(post="beside"))]
    im = Image.new("RGB", (gap + len(opts) * (cw + gap), 560), "white")
    dr = ImageDraw.Draw(im)
    for i, (name, kw) in enumerate(opts):
        x, kw = gap + i * (cw + gap), dict(depth=8.0, **kw)
        g = measure((name, side_legs, FULL, FULL, TALL, kw))["g15"]
        dr.text((x, 30), name, fill=INK, font=font(36, True))
        im.paste(elevation(side_legs, FULL, TALL, kw), (x, 95))
        dr.text((x, 490), f"tall 6x6 part {g:.0f} g", fill=INK, font=font(28))
    im.save(Path(__file__).parent.parent / "docs/images/explore-support-filament/legs-or-posts.png")
