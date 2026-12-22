#!/usr/bin/env python3
"""To-scale SVG drawings for docs/explore-pins-and-clips.md, from the numbers in
compare_pins_clips.py. Screenshot them at 2x for the PNGs in docs/images/explore-pins-and-clips/.

    python3 tools/sketch_pins_clips.py OUT_DIR
"""
import sys
from pathlib import Path

from compare_pins_clips import ADAPTER_PITCH, C, FIT, HOLE, PIN_D, PIN_HOLE_D, PIN_L, PIN_SPLIT_D, PIN_SPLIT_W, SKIN, SLOT, envelope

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


def pin_plan(cx, both=True):
    """One end (or both) of a pin seen from above, sticking out toward +y from y = 0."""
    r, L, c, s = PIN_D / 2, PIN_L / 2, 0.6, PIN_SPLIT_W / 2
    root = L - PIN_SPLIT_D
    end = [(r, 0), (r, L - c), (r - c, L), (s, L), (s, root), (-s, root), (-s, L), (-r + c, L), (-r, L - c), (-r, 0)]
    return [(cx + x, y) for x, y in end + ([(-x, -y) for x, y in end] if both else [])]


def clip_half():
    """Half a clip, seen from above, into the part (y negative)."""
    h = [(C["SLOT_MOUTH_W"] / 2 - FIT, 0), (C["SLOT_MOUTH_W"] / 2 - FIT, C["SLOT_MOUTH_D"] - FIT),
         (C["SLOT_TAPER_W"] / 2 - FIT, C["SLOT_MOUTH_D"] - FIT), (C["SLOT_NECK_W"] / 2 - FIT, C["SLOT_NECK_D"]),
         (C["SLOT_DETENT_W"] / 2 - FIT, C["SLOT_DETENT_D0"]), (C["SLOT_DETENT_W"] / 2 - FIT, C["SLOT_DETENT_D1"]),
         (C["SLOT_NECK_W"] / 2 - FIT, C["SLOT_DETENT_D1"]), (C["SLOT_NECK_W"] / 2 - FIT, C["SLOT_D"] - FIT)]
    return [(w, -d) for w, d in h] + [(-w, -d) for w, d in reversed(h)]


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
    s, S = Sheet(1240, 660), 5
    s.text(40, 46, "Tall facade on a support, cut through a joint column", 25, True)
    H, h, base = C["SUPPORT_H_TALL"] + C["TILE_T"], C["SUPPORT_H_TALL"], 575
    rows = (C["SLOT_ROW_LOW"], h - C["SLOT_ROW_TOP_DROP"])
    for x0, name, body, o, hh, col in ((60, "Today: clips, 15mm body", 15, SLOT, SLOT_H, CLIP),
                                      (460, "Clips, 12.6mm body", 12.6, SLOT, SLOT_H, CLIP),
                                      (860, "Pins, 8mm body", 8, HOLE, PIN_HOLE_D, PIN)):
        s.text(x0, 90, name, 19, True)
        xf = x0 + 15 * S                                          # joint plane, the same in each
        s.rect(xf - body * S, base - H * S, body * S, H * S, PLASTIC, EDGE)
        T = C["FRAME_T"]
        s.rect(xf + 3, base - T * S, T * S, T * S, "#dfe6e3", EDGE)
        s.rect(xf + 3, base - h * S, T * S, T * S, "#dfe6e3", EDGE)
        s.rect(xf + 3, base - (h + 14) * S, 34 * S, 14 * S, "#eef2f0", EDGE)
        s.text(xf + 14, base - (h + 5.5) * S, "walkway tile", 15, color=MUTED)
        s.text(xf + 3 + T * S + 10, base - 25, "support", 15, color=MUTED)
        d = o[-1][0]
        for r in rows:
            s.rect(xf - d * S, base - (r + hh / 2) * S, 2 * d * S + 3, hh * S, col)
        s.dim(xf - body * S, base + 14, xf, base + 14, f"{body}")
        s.dim(xf + 40 * S, base - H * S, xf + 40 * S, base, "90.2")
    s.text(40, 640, "Heights do not change: a pin hole is as tall as a clip slot. Only the depth does.", 17)
    s.save(path)


def combine(path):
    s = Sheet(1240, 800)
    s.text(40, 46, "Pins alongside clips", 25, True)
    # 1. adapter in 3D
    s.text(40, 92, "1. Adapter: half a clip, two pin ends", 19, True)
    # Turned so the pins point at the viewer; the shapes are symmetric.
    S, ox, oy, t = 14, 240, 282, C["SLOT_H"] - 2 * FIT
    iso = lambda x, y, z: (ox + (x + y) * .82 * S, oy + (x - y) * .42 * S - z * S)
    turn = lambda pts: [(x, -y) for x, y in pts]
    solids = [(turn(clip_half()), t, CLIP)] + [(turn(pin_plan(c, False)), 3.19, PIN) for c in (-4, 4)]
    for pts, hgt, col in solids:
        lo = t - hgt                                              # flats level with the top, as in use
        n = len(pts)
        area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
        order = sorted(range(n), key=lambda i: pts[i][0] - pts[i][1] + pts[(i + 1) % n][0] - pts[(i + 1) % n][1])
        for i in order:
            a, b = pts[i], pts[(i + 1) % n]
            nx, ny = (b[1] - a[1], a[0] - b[0]) if area > 0 else (a[1] - b[1], b[0] - a[0])
            if nx - ny > 0:
                q = [iso(*a, lo), iso(*b, lo), iso(*b, t), iso(*a, t)]
                s.poly(q, col, "#fff", sw=.8)
                s.poly(q, "rgba(0,0,0,.28)")
        s.poly([iso(*p, t) for p in pts], col, "#fff", sw=1)
    s.text(40, 415, "Prints flat, like today's clip", 16, color=MUTED)
    # 2. adapter in use, from above
    s.text(560, 92, "2. It turns a slot on a printed part into a pin joint", 19, True)
    S, x0, y0 = 11, 600, 120
    P = lambda pts, cx, cy: [(cx + x * S, cy - y * S) for x, y in pts]
    cx, face = x0 + 19 * S, y0 + 12.7 * S
    s.rect(cx - 9 * S, y0 - 0 * S + 3.2 * S, 18 * S, 9.5 * S - 2, PLASTIC, EDGE)
    s.rect(x0, face + 2, 38 * S, 12.7 * S, "#dfe6e3", EDGE)
    s.poly([(cx + w * S, face + 2 + d * S) for d, w in SLOT] + [(cx - w * S, face + 2 + d * S) for d, w in reversed(SLOT)], "#fff")
    for c in (4, -4):
        r = PIN_HOLE_D / 2
        s.rect(cx + (c - r) * S, face - 2 - HOLE[-1][0] * S, 2 * r * S, HOLE[-1][0] * S, "#fff")
    s.poly(P(clip_half(), cx, face), CLIP)
    for p in (pin_plan(4, False), pin_plan(-4, False)):
        s.poly(P(p, cx, face), PIN)
    s.text(cx + 9 * S + 12, y0 + 7 * S, "new small piece, 5.5mm deep or more", 16)
    s.text(x0 + 38 * S + 12, face + 7 * S, "support you", 16)
    s.text(x0 + 38 * S + 12, face + 9 * S, "already printed", 16)
    # 3. facade ends
    s.text(40, 470, "3. Facade ends: where a pin fits beside today's clips", 19, True)
    S, base = 3, 765
    for x, H, inset, name in ((60, 90.2, C["END_SLOT_INSET"], "Tall: one or more pins fit between the clips"),
                              (640, 39.4, C["END_SLOT_INSET_LOW"], "Low: 5.4mm between the clips, a pin needs 7.4")):
        s.rect(x, base - H * S, 15 * S, H * S, PLASTIC, EDGE)
        for z in (inset, H - inset):
            s.rect(x + (7.5 - SLOT_H / 2) * S, base - (z + 7) * S, SLOT_H * S, 14 * S, CLIP)
        if H > 50:
            s.out.append(f'<circle cx="{x + 7.5 * S}" cy="{base - H / 2 * S}" r="{PIN_HOLE_D / 2 * S}" fill="{PIN}"/>')
        s.text(x + 15 * S + 20, base - H / 2 * S + 6, name, 17)
    s.save(path)


def low(path):
    s, S = Sheet(1240, 900), 7.5
    s.text(40, 46, "Low facade: joints at the bottom and the top", 25, True)
    h, T, tile, base = C["SUPPORT_H_LOW"], C["FRAME_T"], C["TILE_T"], 480
    H = h + tile
    lift = (C["SLOT_H"] - 2 * FIT) / 2 - 1.305                     # adapter pins sit level with the clip's top
    bottom, top = C["SLOT_ROW_LOW"], h + C["SLOT_ROW_TILE"]
    for x0, name, note, body, rows, pins in (
            (60, "Today", "15mm, bottom clip only", 15, (bottom,), False),
            (450, "Today's clips, top and bottom", "12.6mm", 12.6, (bottom, top), False),
            (840, "Pin adapters, top and bottom", "8mm", 8, (bottom, top), True)):
        s.text(x0, 90, name, 19, True)
        s.text(x0, 116, note, 16, color=MUTED)
        xf = x0 + 15 * S
        s.rect(xf - body * S, base - H * S, body * S, H * S, PLASTIC, EDGE)
        s.rect(xf + 2, base - h * S, T * S, h * S, "#dfe6e3", EDGE)
        s.rect(xf + 2, base - H * S, 26 * S, tile * S, "#eef2f0", EDGE)
        s.text(xf + 12 * S, base - (h + 5.8) * S, "walkway tile", 15, color=MUTED)
        s.text(xf + T * S + 12, base - 12 * S, "support", 15, color=MUTED)
        for r in rows:
            t, d = C["SLOT_H"] - 2 * FIT, C["SLOT_D"] - FIT
            s.rect(xf - (0 if pins else d * S), base - (r + t / 2) * S, (d if pins else 2 * d) * S, t * S, CLIP)
            if pins:
                s.rect(xf - PIN_L / 2 * S, base - (r + t / 2) * S, PIN_L / 2 * S, 3.19 * S, PIN)
        s.dim(xf - body * S, base + 14, xf, base + 14, f"{body}")
    S, x0, base, L = 5.5, 60, 830, C["MODULE"]
    s.text(40, 572, "Back of the 8mm version, 6 inch", 19, True)
    s.rect(x0, base - H * S, L * S, H * S, PLASTIC, EDGE)
    for r in (bottom, top):
        for c in (C["SLOT_FIRST"], C["SLOT_FIRST"] + C["SLOT_PITCH"]):
            for o in (-ADAPTER_PITCH / 2, ADAPTER_PITCH / 2):
                s.out.append(f'<circle cx="{x0 + (c + o) * S:.1f}" cy="{base - (r + lift) * S:.1f}" r="{PIN_HOLE_D / 2 * S:.1f}" fill="{PIN}"/>')
    s.text(x0 + L * S + 24, base - (top - 1) * S, "4 holes for 2 adapters", 16)
    s.text(x0 + L * S + 24, base - (top - 5) * S, "into the tile's edge slots", 16)
    s.text(x0 + L * S + 24, base - (bottom + 1) * S, "4 holes for 2 adapters", 16)
    s.text(x0 + L * S + 24, base - (bottom - 3) * S, "into the support's slots", 16)
    s.text(40, 880, "Purple: pin ends. Orange: clips. Slots in the support and tile are where they are today.", 16, color=MUTED)
    s.save(path)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    for f in (space, pieces, section, combine, low):
        f(out / f"{f.__name__}.svg")
