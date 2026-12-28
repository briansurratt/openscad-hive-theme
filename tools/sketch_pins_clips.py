#!/usr/bin/env python3
"""To-scale SVG drawings for docs/explore-pins-and-clips.md, from the numbers in
compare_pins_clips.py. Screenshot them at 2x for the PNGs in docs/images/explore-pins-and-clips/.

    python3 tools/sketch_pins_clips.py OUT_DIR
"""
import sys
from pathlib import Path

from compare_pins_clips import C, FIT, HOLE, PIN_D, PIN_HOLE_D, PIN_L, SKIN, SLOT, envelope
from estimate_pin_system import BODY, DEPTH, RING, ROW, columns

INK, PLASTIC, EDGE, CLIP, PIN, BAD, MUTED = "#1e2624", "#b9d3c9", "#3e7062", "#d98a1f", "#5b4bb0", "#c62828", "#5d6b67"
SLOT_H = C["SLOT_H"]
THIN_TILE = 6.8                                                    # 1.6mm above the pin hole, paving included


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


def tiles(path):
    """Edge pins against the paving, the tile at 14mm, 8mm and 6.8mm, and cuts through the joint."""
    s, S = Sheet(1240, 1230), 11
    p, w, L = C["OCT_PITCH"], C["OCT_GROOVE_W"], C["HALF"]
    x0 = 60
    s.text(40, 46, "Edge pins line up with the middle of an octagon", 25, True)
    s.text(x0, 92, "From above, 3 inches of a joining edge (dots left out)", 19, True)
    y0, depth = 110, 1.5 * p                                       # joint face along the top
    s.rect(x0, y0, L * S, depth * S, "#8fb0a4", EDGE)
    top = y0 + depth * S
    a, side = (p - w) / 2, (p - w) * (2 ** .5 - 1) / 2
    for i in range(round(L / p)):
        for j in (0, 1):
            cx, cy = x0 + (i + .5) * p * S, y0 + (j + .5) * p * S
            s.poly([(cx + u * S, min(cy + v * S, top)) for u, v in
                    ((side, -a), (a, -side), (a, side), (side, a), (-side, a), (-a, side), (-a, -side), (-side, -a))],
                   PLASTIC)
    for c in columns(L):
        s.rect(x0 + (c - PIN_HOLE_D / 2) * S, y0, PIN_HOLE_D * S, HOLE[-1][0] * S, PIN)
    s.text(x0 + L * S + 24, y0 + 30, "purple: pin holes,", 16)
    s.text(x0 + L * S + 24, y0 + 54, "inside the edge", 16)
    r, flat = PIN_HOLE_D / 2, 1.305 + FIT
    half = (r * r - flat * flat) ** .5
    for y, t, z, name in ((400, C["TILE_T"], C["TILE_T"] / 2, "14mm"), (600, 8, SKIN + r, "8mm"),
                          (734, THIN_TILE, SKIN + r, f"{THIN_TILE:g}mm")):
        s.text(x0, y - 14, f"Joining edge, {name}, cut 1mm in from the face", 19, True)
        d = C["OCT_GROOVE_D"]
        pts = [(0, t - d)]
        for i in range(round(L / p)):
            pts += [(i * p + w / 2, t), ((i + 1) * p - w / 2, t), ((i + 1) * p, t - d)]
        s.poly([(x0 + u * S, y + (t - v) * S) for u, v in pts + [(L, 0), (0, 0)]], PLASTIC, EDGE)
        for c in columns(L):
            cx, cy = x0 + c * S, y + (t - z) * S
            s.out.append(f'<path d="M{cx - half * S} {cy - flat * S}L{cx + half * S} {cy - flat * S}'
                         f'A{r * S} {r * S} 0 1 1 {cx - half * S} {cy - flat * S}Z" fill="{PIN}"/>')
        s.dim(x0 + L * S + 24, y, x0 + L * S + 24, y + t * S, f"{t:g}: {t - z - flat:.1f} above the hole, {z - r:.1f} below")

    S, reach, y, z = 21, 8, 940, SKIN + r                          # cuts along the pin, two tiles meeting
    lead, d = C["PIN_LEAD"], C["OCT_GROOVE_D"]
    s.text(x0, 868, "Cut through the joint along a pin, two tiles meeting", 19, True)
    for k, (t, fill, name) in enumerate(((8, 0, "8mm"), (THIN_TILE, 0, f"{THIN_TILE:g}mm"),
                                         (THIN_TILE, 1, f"{THIN_TILE:g}mm, groove filled above the pin"))):
        cx, base = x0 + (reach + k * 18.2) * S, y + 8 * S           # undersides level
        at = lambda u, v: (cx + u * S, base - v * S)
        s.text(cx - reach * S, 912, name, 17, True)
        for m in (-1, 1):
            face = [(0, t)] if fill else [(d, t), (0, t - d)]
            s.poly([at(m * u, v) for u, v in [(reach, 0), (reach, t)] + face + [(0, 0)]], PLASTIC, EDGE)
            s.poly([at(m * u, v) for u, v in ((0, z + flat + lead), (lead, z + flat), (HOLE[-1][0], z + flat),
                                              (HOLE[-1][0], z - r), (lead, z - r), (0, z - r - lead))], "#fff", EDGE, sw=1)
        s.poly([at(u, v) for u, v in ((-PIN_L / 2, z - PIN_D / 2), (PIN_L / 2, z - PIN_D / 2),
                                      (PIN_L / 2, z + flat - FIT), (-PIN_L / 2, z + flat - FIT))], PIN)
        seam = t - z - flat - (0 if fill else d)
        s.text(cx - reach * S, base + 30, f"At the seam: {seam:.1f}mm above the hole,", 16, color=BAD if seam < 1 else INK)
        s.text(cx - reach * S, base + 53, f"{seam - lead:.1f}mm at the very lip", 16, color=BAD if seam < 1 else INK)
    s.text(x0, 1195, "Purple is the pin. White is the gap around it, wider at the mouth so the pin finds its way in.", 16, color=MUTED)
    s.save(path)


def standing(path):
    """A 6x6 tile printed standing on its edge: which test pair each of its edges prints like."""
    s, S, GOOD = Sheet(1240, 700), 3, "#2e7d4f"
    p, w, L = C["OCT_PITCH"], C["OCT_GROOVE_W"], C["MODULE"]
    x0, y0 = 250, 120
    s.text(40, 46, "One 6x6 tile, printed standing up: it has both kinds of edge", 25, True)
    s.rect(x0, y0, L * S, L * S, "#8fb0a4", EDGE)
    a, side = (p - w) / 2, (p - w) * (2 ** .5 - 1) / 2
    for i in range(round(L / p)):
        for j in range(round(L / p)):
            cx, cy = x0 + (i + .5) * p * S, y0 + (j + .5) * p * S
            s.poly([(cx + u * S, cy + v * S) for u, v in
                    ((side, -a), (a, -side), (a, side), (side, a), (-side, a), (-a, side), (-a, -side), (-side, -a))], PLASTIC)
    d, e = PIN_HOLE_D * S, HOLE[-1][0] * S
    for c in columns(L):
        for y in (y0, y0 + L * S - e):
            s.rect(x0 + c * S - d / 2, y, d, e, GOOD)
        for x in (x0, x0 + L * S - e):
            s.rect(x, y0 + c * S - d / 2, e, d, BAD)
    s.rect(x0 - 70, y0 + L * S, L * S + 140, 12, "#c9ceca")
    s.text(x0 + L * S / 2, y0 + L * S + 34, "print bed", 16, anchor="middle", color=MUTED)
    s.text(x0 + L * S / 2, y0 - 12, "Top edge: like the 1-pip pieces, fine", 18, True, "middle", GOOD)
    s.text(x0 + L * S / 2, y0 + L * S + 62, "Bottom edge: like the 1-pip pieces, fine", 18, True, "middle", GOOD)
    y = y0 + L * S / 2
    for x, anchor, name in ((x0 - 18, "end", "Left edge:"), (x0 + L * S + 18, "start", "Right edge:")):
        for k, line in enumerate((name, "like the 2-pip", "pieces, gap")):
            s.text(x, y - 20 + 24 * k, line, 18, True, anchor, BAD)
    for k, (col, line) in enumerate(((GOOD, "Holes point up or down,"), (GOOD, "as in the 1-pip pieces"),
                                     (BAD, "Holes point sideways,"), (BAD, "as in the 2-pip pieces"))):
        yy = 165 + 26 * k + (14 if k > 1 else 0)
        if k % 2 == 0:
            s.rect(925, yy - 14, 16, 16, col)
        s.text(952, yy, line, 17)
    s.save(path)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    for f in (space, pieces, section, tiles, standing):
        f(out / f"{f.__name__}.svg")
