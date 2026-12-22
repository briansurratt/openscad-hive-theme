#!/usr/bin/env python3
"""To-scale SVG drawings for docs/explore-pins-and-clips.md, from the numbers in
compare_pins_clips.py. Screenshot them at 2x for the PNGs in docs/images/explore-pins-and-clips/.

    python3 tools/sketch_pins_clips.py OUT_DIR
"""
import sys
from pathlib import Path

from compare_pins_clips import C, FIT, HOLE, PIN_D, PIN_HOLE_D, PIN_L, SKIN, SLOT, envelope
from estimate_pin_system import BODY, DEPTH, RING, ROW

INK, PLASTIC, EDGE, CLIP, PIN, BAD, MUTED = "#1e2624", "#b9d3c9", "#3e7062", "#d98a1f", "#5b4bb0", "#c62828", "#5d6b67"
SLOT_H = C["SLOT_H"]


class Sheet:
    def __init__(self, w, h):
        self.w, self.h, self.out = w, h, []

    def text(self, x, y, s, size=17, bold=False, anchor="start", color=INK):
        self.out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{color}" '
                        f'font-weight="{700 if bold else 400}">{s}</text>')

    def poly(self, pts, fill, stroke="none", sw=1.5, dash=""):
        p = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        self.out.append(f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-dasharray="{dash}"/>')

    def rect(self, x, y, w, h, fill, stroke="none", **k):
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], fill, stroke, **k)

    def dim(self, x0, y0, x1, y1, label, off=0):
        """Dimension line with end ticks; horizontal or vertical."""
        flat = y0 == y1
        for x, y in ((x0, y0), (x1, y1)):
            a, b = (0, 6) if flat else (6, 0)
            self.out.append(f'<path d="M{x - a} {y - b}L{x + a} {y + b}" stroke="{MUTED}" stroke-width="1.5"/>')
        self.out.append(f'<path d="M{x0} {y0}L{x1} {y1}" stroke="{MUTED}" stroke-width="1.5"/>')
        if flat:
            self.text((x0 + x1) / 2, y0 + 23 + off, label, 16, anchor="middle")
        else:
            self.text(x0 + 12, (y0 + y1) / 2 + 6 + off, label, 16)

    def save(self, path):
        Path(path).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                              f'viewBox="0 0 {self.w} {self.h}" font-family="DejaVu Sans, Arial, sans-serif">'
                              f'<rect width="100%" height="100%" fill="#fff"/>{"".join(self.out)}</svg>')


def pocket(outline, face, at, size):
    """Pocket outline in a square piece of the given size, from one of its faces."""
    half = [(at + w, d) for d, w in outline] + [(at - w, d) for d, w in reversed(outline)]
    return [{"front": (a, d), "back": (a, size - d), "left": (d, a), "right": (size - d, a)}[face] for a, d in half]


def space(path):
    s, S = Sheet(1200, 560), 17
    s.text(40, 46, "Space each joint needs, with 1.6mm of plastic around it", 25, True)
    for x0, name, o, hh, col in ((60, "Clip slot", SLOT, SLOT_H, CLIP), (690, "Pin hole", HOLE, PIN_HOLE_D, PIN)):
        w, d, h = envelope(o, hh)
        s.text(x0, 95, name, 21, True)
        s.text(x0, 122, "From above (joint face at the top)", 16, color=MUTED)
        y = 145
        s.rect(x0, y, w * S, d * S, PLASTIC, EDGE)
        s.poly([(x0 + (w / 2 + a) * S, y + b * S) for a, b in
                [(ww, dd) for dd, ww in o] + [(-ww, dd) for dd, ww in reversed(o)]], col)
        s.dim(x0 + w * S + 16, y, x0 + w * S + 16, y + d * S, f"{d:.1f} deep")
        y = 395
        s.text(x0, y - 14, "Looking at the joint face", 16, color=MUTED)
        s.rect(x0, y, w * S, h * S, PLASTIC, EDGE)
        cx, cy = x0 + w / 2 * S, y + h / 2 * S
        if col == CLIP:
            s.rect(cx - 7 * S, cy - hh / 2 * S, 14 * S, hh * S, col)
        else:
            r, f = hh / 2 * S, (1.305 + FIT) * S               # flat on top: it roofs itself
            c = (r * r - f * f) ** .5
            s.out.append(f'<path d="M{cx - c} {cy - f}L{cx + c} {cy - f}A{r} {r} 0 1 1 {cx - c} {cy - f}Z" fill="{col}"/>')
        s.dim(x0 + w * S + 16, y, x0 + w * S + 16, y + h * S, f"{h:.1f} high")
        s.dim(x0, y + h * S + 12, x0 + w * S, y + h * S + 12, f"{w:.1f}")
    s.save(path)


def pieces(path):
    s, S = Sheet(1240, 760), 6.4
    s.text(40, 46, "Small square pieces from above, one joint on every face at the same height", 25, True)
    sizes = ((15, "Corner post, 15mm"), (19.05, "0.75 inch"), (25.4, "1 inch"), (38.1, "1.5 inch"))
    for y0, o, col, name in ((100, SLOT, CLIP, "Clips"), (450, HOLE, PIN, "Pins")):
        s.text(40, y0 + 30, name, 21, True)
        x = 170
        for size, label in sizes:
            bad = o is SLOT and size < 33
            s.rect(x, y0, size * S, size * S, PLASTIC, EDGE)
            for f in ("front", "back", "left", "right"):
                p = [(x + a * S, y0 + b * S) for a, b in pocket(o, f, size / 2, size)]
                s.poly(p, BAD if bad else col, "#fff", sw=1)
            s.text(x, y0 - 12, label, 16, color=MUTED)
            s.text(x, y0 + size * S + 24, "Pockets collide" if bad else "Fits", 16, True, color=BAD if bad else EDGE)
            x += size * S + 110
    s.save(path)


def section(path):
    s, S, base = Sheet(1300, 590), 4.4, 520
    s.text(40, 46, "Facade on a support and tile, cut through a joint", 25, True)
    tile = C["TILE_T"]
    for x0, name, h, body, member, ring in (
            (50, "Tall, today", C["SUPPORT_H_TALL"], 15, C["FRAME_T"], C["RING_H"]),
            (360, "Tall, pins", C["SUPPORT_H_TALL"], BODY, DEPTH, RING),
            (670, "Low, today", C["SUPPORT_H_LOW"], 15, C["FRAME_T"], C["RING_H"]),
            (980, "Low, pins", C["SUPPORT_H_LOW"], BODY, DEPTH, RING)):
        pins, tall, H = body == BODY, h == C["SUPPORT_H_TALL"], h + tile
        s.text(x0, 90, name, 19, True)
        xf = x0 + 15 * S
        s.rect(xf - body * S, base - H * S, body * S, H * S, PLASTIC, EDGE)
        if tall:                                                  # what the cut shows at this joint
            s.rect(xf + 2, base - ring * S, member * S, ring * S, "#dfe6e3", EDGE)
            t = C["TOP_H"] if not pins else 25.35                 # the arch, 19.05 from the end
            s.rect(xf + 2, base - h * S, member * S, t * S, "#dfe6e3", EDGE)
        else:
            s.rect(xf + 2, base - (ring if pins else h) * S, member * S, (ring if pins else h) * S, "#dfe6e3", EDGE)
        s.rect(xf + 2, base - H * S, 34 * S, tile * S, "#eef2f0", EDGE)
        s.text(xf + 13 * S, base - (h + 5.5) * S, "walkway tile", 14, color=MUTED)
        s.text(xf + (member + 3) * S, base - 2 * S, "support", 14, color=MUTED)
        rows = (ROW, h + tile / 2) if pins else (C["SLOT_ROW_LOW"],) + ((h - C["SLOT_ROW_TOP_DROP"],) if tall else ())
        d, t = (PIN_L / 2, PIN_D) if pins else (C["SLOT_D"] - FIT, C["SLOT_H"] - 2 * FIT)
        for r in rows:
            s.rect(xf - d * S, base - (r + t / 2) * S, 2 * d * S, t * S, PIN if pins else CLIP)
        s.dim(xf - body * S, base + 14, xf, base + 14, f"{body:g}")
    s.save(path)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    for f in (space, pieces, section):
        f(out / f"{f.__name__}.svg")
