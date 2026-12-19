#!/usr/bin/env python3
"""Plan-view sketches for docs/explore-corners-curves.md (standard library only).

Exploration aid, not production geometry. Writes SVGs to
docs/images/explore-corners-curves/. Run: python3 tools/sketch_corners_curves.py
"""
import math
import os

G = 25.4                 # GRID
M = 6 * G                # MODULE
H = 3 * G                # HALF
D = 15.0                 # FACADE_BODY (plain); relief adds to this
P = 0.5 * G              # OCT_PITCH
GROOVE = 2.0

OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "images", "explore-corners-curves")

SUPPORT = "fill:#d9d9d9;stroke:#555;stroke-width:0.8"
FACADE = "fill:#8cc7ae;stroke:#2f6b55;stroke-width:0.8"
FACADE_ALT = "fill:#c3e3d5;stroke:#2f6b55;stroke-width:0.8"
POST = "fill:#3f8f72;stroke:#1d4a3a;stroke-width:0.8"
CLASH = "fill:#e05a5a;fill-opacity:0.55;stroke:#a00;stroke-width:0.6"
SLOT = "fill:#222"
GRID_MINOR = "stroke:#e6e6e6;stroke-width:0.4"
GRID_MAJOR = "stroke:#b0b0b0;stroke-width:0.8;stroke-dasharray:4 3"


class Sketch:
    def __init__(self, x0, y0, x1, y1, title, scale=2.0):
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1
        self.title = title
        self.scale = scale
        self.body = []
        self.defs = []

    def _pts(self, pts):
        return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)

    def poly(self, pts, style):
        self.body.append(f'<polygon points="{self._pts(pts)}" style="{style}"/>')

    def rect(self, x, y, w, h, style):
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], style)

    def line(self, a, b, style):
        self.body.append(f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" style="{style}"/>')

    def raw(self, s):
        self.body.append(s)

    def text(self, x, y, s, size=7, anchor="middle", color="#222"):
        # text is written in a flipped group so it reads upright
        self.body.append(
            f'<text x="{x:.2f}" y="{-y:.2f}" transform="scale(1,-1)" font-size="{size}" '
            f'font-family="sans-serif" text-anchor="{anchor}" fill="{color}">{s}</text>')

    def grid(self):
        x = math.floor(self.x0 / G) * G
        while x <= self.x1:
            major = abs(round(x / M) * M - x) < 1e-6
            self.line((x, self.y0), (x, self.y1), GRID_MAJOR if major else GRID_MINOR)
            x += G
        y = math.floor(self.y0 / G) * G
        while y <= self.y1:
            major = abs(round(y / M) * M - y) < 1e-6
            self.line((self.x0, y), (self.x1, y), GRID_MAJOR if major else GRID_MINOR)
            y += G

    def save(self, name):
        w, h = self.x1 - self.x0, self.y1 - self.y0
        fs = min(8.0, w / len(self.title) * 1.8)
        th = fs * 1.75
        svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * self.scale:.0f}" '
            f'height="{(h + th) * self.scale:.0f}" viewBox="{self.x0} {-self.y1 - th} {w} {h + th}">',
            f'<rect x="{self.x0}" y="{-self.y1 - th}" width="{w}" height="{h + th}" fill="white"/>',
            f'<text x="{self.x0 + 3}" y="{-self.y1 - fs / 2}" font-size="{fs:.2f}" font-family="sans-serif" '
            f'font-weight="bold">{self.title}</text>',
            f"<defs>{''.join(self.defs)}</defs>",
            '<g transform="scale(1,-1)">',
            *self.body,
            "</g></svg>",
        ]
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, name), "w") as f:
            f.write("\n".join(svg))


def arc_pts(cx, cy, r, a0, a1, n=48):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def annulus(cx, cy, r0, r1, a0, a1):
    return arc_pts(cx, cy, r1, a0, a1) + arc_pts(cx, cy, r0, a1, a0)


def face_slots(s, a, b, normal, offsets=(1.5 * G, 4.5 * G)):
    """Flat slots in a face from a to b, cut along -normal. Drawn as small rects."""
    ax, ay = a
    ux, uy = (b[0] - ax) / math.dist(a, b), (b[1] - ay) / math.dist(a, b)
    nx, ny = normal
    for o in offsets:
        cx, cy = ax + ux * o, ay + uy * o
        w, d = 14 / 2, 10.43
        s.poly([(cx - ux * w, cy - uy * w), (cx + ux * w, cy + uy * w),
                (cx + ux * w - nx * d, cy + uy * w - ny * d), (cx - ux * w - nx * d, cy - uy * w - ny * d)], SLOT)


def end_slot(s, c, inward, across):
    """On-edge end slot seen in plan: 4.2 wide across the depth, 10.43 deep."""
    cx, cy = c
    ix, iy = inward
    ax, ay = across
    w, d = 4.2 / 2, 10.43
    s.poly([(cx - ax * w, cy - ay * w), (cx + ax * w, cy + ay * w),
            (cx + ax * w + ix * d, cy + ay * w + iy * d), (cx - ax * w + ix * d, cy - ay * w + iy * d)], SLOT)


# --------------------------------------------------------------------------- corners
def outside(name, title, variant):
    s = Sketch(-45, -45, M + 10, M + 10, title)
    s.grid()
    s.rect(0, 0, M, M, SUPPORT)
    s.text(M / 2, M / 2, "standard support", 8)
    if variant == "post":
        s.rect(0, -D, M, D, FACADE)
        s.rect(-D, 0, D, M, FACADE)
        s.rect(-D, -D, D, D, POST)
        s.poly([(-D, -D + 6), (-D - 8, -D - 8), (-D + 6, -D)], POST)  # optional rib relief
        end_slot(s, (0, -D / 2), (1, 0), (0, 1))
        end_slot(s, (0, -D / 2), (-1, 0), (0, 1))
        end_slot(s, (-D / 2, 0), (0, 1), (1, 0))
        end_slot(s, (-D / 2, 0), (0, -1), (1, 0))
        s.text(-D - 4, -D - 18, "corner post (Hive rib)", 6, "start")
    elif variant == "extend":
        s.rect(0, -D, M, D, FACADE)
        s.rect(-D, -D, D, D, FACADE_ALT)
        s.rect(-D, 0, D, M, FACADE)
        end_slot(s, (-D / 2, 0), (0, -1), (1, 0))
        end_slot(s, (-D / 2, 0), (0, 1), (1, 0))
        s.text(-D - 2, -D - 10, "extended end (+D)", 6, "start")
    elif variant == "mitre":
        s.poly([(0, 0), (M, 0), (M, -D), (-D, -D)], FACADE)
        s.poly([(0, 0), (0, M), (-D, M), (-D, -D)], FACADE)
        # slot normal to the mitre face, centred on it
        c = (-D / 2, -D / 2)
        r2 = 1 / math.sqrt(2)
        end_slot(s, c, (r2, -r2), (r2, r2))
        end_slot(s, c, (-r2, r2), (r2, r2))
        s.text(-D - 2, -D - 10, "45° mitre", 6, "start")
    elif variant == "wrap_full":
        s.poly([(-D, -D), (M, -D), (M, 0), (0, 0), (0, M), (-D, M)], FACADE_ALT)
        end_slot(s, (M, -D / 2), (-1, 0), (0, 1))
        end_slot(s, (-D / 2, M), (0, -1), (1, 0))
        s.text(-D - 2, -D - 10, "L facade, full 6\" legs (2 back slots per leg per row)", 6, "start")
    elif variant == "wrap":
        s.poly([(-D, -D), (H, -D), (H, 0), (0, 0), (0, H), (-D, H)], FACADE_ALT)
        s.rect(H, -D, H, D, FACADE)
        s.rect(-D, H, D, H, FACADE)
        end_slot(s, (H, -D / 2), (1, 0), (0, 1))
        end_slot(s, (H, -D / 2), (-1, 0), (0, 1))
        end_slot(s, (-D / 2, H), (0, 1), (1, 0))
        end_slot(s, (-D / 2, H), (0, -1), (1, 0))
        s.text(-D - 2, -D - 10, "L facade, 3\" legs + half facades", 6, "start")
    face_slots(s, (0, 0), (M, 0), (0, -1))
    face_slots(s, (0, 0), (0, M), (-1, 0))
    s.save(name)


def inside(name, title, variant):
    s = Sketch(M - 70, M - 70, 2 * M + 10, 2 * M + 10, title)
    s.grid()
    s.rect(M, 0, M, M, SUPPORT)
    s.rect(0, M, M, M, SUPPORT)
    s.rect(0, 0, M, M, SUPPORT)
    y0 = M
    if variant == "short":
        s.rect(M, y0, M, D, FACADE)
        s.rect(M, M + D, D, M - D, FACADE_ALT)
        s.text(M + D + 4, 1.5 * M, "facade shortened by D", 6, "start")
        s.text(1.6 * M, M + D + 6, "standard facade", 6)
    elif variant == "clash":
        s.rect(M, y0, M, D, FACADE)
        s.rect(M, M, D, M, FACADE)
        s.rect(M, M, D, D, CLASH)
        s.text(M + D + 4, M + D + 6, "two standard facades overlap D × D", 6, "start")
    elif variant == "mitre":
        s.poly([(M, M), (2 * M, M), (2 * M, M + D), (M + D, M + D)], FACADE)
        s.poly([(M, M), (M, 2 * M), (M + D, 2 * M), (M + D, M + D)], FACADE)
        r2 = 1 / math.sqrt(2)
        c = (M + D / 2, M + D / 2)
        end_slot(s, c, (r2, -r2), (r2, r2))
        end_slot(s, c, (-r2, r2), (r2, r2))
        s.text(M + D + 4, M + D + 6, "45° mitres", 6, "start")
    elif variant == "wrap_full":
        s.poly([(M, M), (2 * M, M), (2 * M, M + D), (M + D, M + D), (M + D, 2 * M), (M, 2 * M)], FACADE_ALT)
        end_slot(s, (2 * M, M + D / 2), (-1, 0), (0, 1))
        end_slot(s, (M + D / 2, 2 * M), (0, -1), (1, 0))
        s.text(M + D + 4, M + D + 6, "inside L facade, full 6\" legs", 6, "start")
    elif variant == "wrap":
        s.poly([(M, M), (M + H, M), (M + H, M + D), (M + D, M + D), (M + D, M + H), (M, M + H)], FACADE_ALT)
        s.rect(M + H, M, H, D, FACADE)
        s.rect(M, M + H, D, H, FACADE)
        s.text(M + D + 4, M + D + 6, "inside L facade + half facades", 6, "start")
    face_slots(s, (M, M), (2 * M, M), (0, 1))
    face_slots(s, (M, M), (M, 2 * M), (1, 0))
    s.save(name)


def post_detail():
    """Close-up of the post: end slots at the same height on both faces cross."""
    s = Sketch(-D - 14, -D - 14, 30, 30, "Post close-up: same-height end slots cross", 6)
    s.grid()
    s.rect(0, 0, 30, 30, SUPPORT)
    s.rect(0, -D, 30, D, FACADE)
    s.rect(-D, 0, D, 30, FACADE)
    s.rect(-D, -D, D, D, POST)
    end_slot(s, (0, -D / 2), (-1, 0), (0, 1))
    end_slot(s, (-D / 2, 0), (0, -1), (1, 0))
    s.rect(-9.6, -9.6, 4.2, 4.2, CLASH)
    s.text(-D / 2, -D - 6, "clash where both", 3.5)
    s.text(-D / 2, -D - 10, "slots cross", 3.5)
    s.save("o1-post-detail.svg")


def post_elevation():
    """Post unfolded: face toward facade A and face toward facade B, tall and low."""
    def slot(s, x, z):
        s.rect(x - 2.1, z - 7, 4.2, 14, SLOT)

    def ghost(s, x, z):
        s.rect(x - 2.1, z - 7, 4.2, 14, "fill:none;stroke:#888;stroke-dasharray:1.5 1;stroke-width:0.5")

    tall, low = 92.2, 41.4
    s = Sketch(-8, -6, 4 * D + 34, tall + 4, "Post faces unfolded: one clip per facade, alternating height", 3)
    x = 0
    for h, zs in ((tall, (19.05, tall - 19.05)), (low, (10.0, low - 10.0))):
        for face, keep in (("A", 0), ("B", 1)):
            s.rect(x, 0, D, h, POST)
            for i, z in enumerate(zs):
                (slot if i == keep else ghost)(s, x + D / 2, z)
            s.text(x + D / 2, -4.5, f"face {face}", 3.5)
            x += D + 2
        x += 6
    s.text(D + 1, tall + 0.5, "tall 92.2", 3.5)
    s.text(3 * D + 13, low + 1.5, "low 41.4", 3.5)
    s.save("o1-post-elevation.svg")


# --------------------------------------------------------------------------- curves
def round_corner():
    s = Sketch(-M - 10, -M - 10, M + 30, M + 30, "C1 round outside corner: quarter disc, r = 6\" (one module)", 1.6)
    s.grid()
    s.poly([(0, 0)] + arc_pts(0, 0, M, 0, 90), SUPPORT)
    s.rect(0, -M, M, M, SUPPORT)
    s.rect(-M, 0, M, M, SUPPORT)
    s.poly(annulus(0, 0, M, M + D, 0, 90), FACADE)
    s.rect(M, -M, D, M, FACADE)
    s.rect(-M, M, M, D, FACADE)
    for a in (45,):
        c = (M * math.cos(math.radians(a)), M * math.sin(math.radians(a)))
        t = (-math.sin(math.radians(a)), math.cos(math.radians(a)))
        n = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        face_slots(s, (c[0] - t[0] * 7, c[1] - t[1] * 7), (c[0] + t[0] * 7, c[1] + t[1] * 7), n, (7,))
    s.text(M * 0.35, M * 0.35, "curved support", 8)
    s.text(M / 2, -M / 2, "straight", 8)
    s.text(-M / 2, M / 2, "straight", 8)
    s.text(M * 0.82, M * 0.95, "convex facade", 7, "start")
    s.text(8, 8, "inside corner (sharp)", 6, "start")
    s.save("c1-round-corner.svg")


def sweep():
    r0, r1 = M, 2 * M
    s = Sketch(-25, -M - 10, 2 * M + 30, 2 * M + 30, "C2 sweep: band from r = 6\" to 12\" in a 2 × 2 footprint, two 45° segments", 1.3)
    s.grid()
    s.poly(annulus(0, 0, r0, r1, 0, 45), SUPPORT)
    s.poly(annulus(0, 0, r0, r1, 45, 90), SUPPORT)
    s.rect(M, -M, M, M, SUPPORT)
    s.rect(-20, M, 20, M, SUPPORT)
    s.poly(annulus(0, 0, r1, r1 + D, 0, 45), FACADE)
    s.poly(annulus(0, 0, r1, r1 + D, 45, 90), FACADE)
    s.rect(r1, -M, D, M, FACADE)
    s.poly(annulus(0, 0, r0 - D, r0, 0, 90), FACADE_ALT)
    s.text(1.25 * M * math.cos(math.radians(22.5)), 1.25 * M * math.sin(math.radians(22.5)), "segment 1", 8)
    s.text(1.25 * M * math.cos(math.radians(67.5)), 1.25 * M * math.sin(math.radians(67.5)), "segment 2", 8)
    s.text(M * 0.45, M * 0.25, "concave facade", 6)
    s.text(M * 0.45, M * 0.17, "(optional)", 6)
    s.text(1.5 * M, -M / 2, "straight", 8)
    s.text(r1 * 0.78, r1 * 0.78, "convex facade", 7, "start")
    s.save("c2-sweep.svg")


def fillet():
    """C3: concave fillet in one module, filling an inside corner. r < 6" avoids cusps."""
    r = 4.5 * G
    s = Sketch(-10, -10, 2 * M + 10, 2 * M + 10, "C3 concave fillet: one module, arc r = 4.5\" (6\" would leave knife-edge tips)", 1.4)
    s.grid()
    s.rect(0, 0, M, M, SUPPORT)
    s.rect(M, 0, M, M, SUPPORT)
    s.rect(0, M, M, M, SUPPORT)
    c = (2 * M, 2 * M)
    s.poly([(M, M), (2 * M, M), (2 * M, 2 * M - r)] + arc_pts(c[0], c[1], r, 270, 180) + [(M, 2 * M)], SUPPORT)
    s.poly(arc_pts(c[0], c[1], r, 270, 180) + arc_pts(c[0], c[1], r - D, 180, 270), FACADE)
    s.raw(f'<polyline points="{s._pts(arc_pts(c[0], c[1], M, 270, 180))}" style="fill:none;stroke:#a00;stroke-width:0.8;stroke-dasharray:3 2"/>')
    s.text(1.25 * M, 1.2 * M, "fillet support", 7)
    s.text(1.7 * M, 1.7 * M, "concave facade", 7)
    s.text(1.55 * M, 1.05 * M, "6\" arc (red): tips go to zero", 5)
    s.text(M / 2, M / 2, "straight", 7)
    s.text(1.5 * M, M / 2, "straight", 7)
    s.text(M / 2, 1.5 * M, "straight", 7)
    s.save("c3-concave-fillet.svg")


def rounded_half(s, x0, y0, corners):
    """Half support [x0, x0+H] x [y0, y0+M] with r = 3" rounding at the x0 corners.

    corners: subset of {"low", "high"} (y0 end and y0+M end)."""
    pts = []
    if "low" in corners:
        pts += arc_pts(x0 + H, y0 + H, H, 270, 180, 24)
    else:
        pts += [(x0 + H, y0), (x0, y0)]
    if "high" in corners:
        pts += arc_pts(x0 + H, y0 + M - H, H, 180, 90, 24)
    else:
        pts += [(x0, y0 + M), (x0 + H, y0 + M)]
    s.poly(pts, SUPPORT)


def arc_slot(s, cx, cy, r, a):
    c = (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    t = (-math.sin(math.radians(a)), math.cos(math.radians(a)))
    n = (math.cos(math.radians(a)), math.sin(math.radians(a)))
    face_slots(s, (c[0] - t[0] * 7, c[1] - t[1] * 7), (c[0] + t[0] * 7, c[1] + t[1] * 7), n, (7,))


TAIL = 12.5   # straight facade end before the curve starts (decision 77)


def rounded_corner_parts(s, flip=False):
    """3" x 3" support [0,H]^2 with its (0,0) corner rounded, flats of TAIL first.

    Draws the support and its facade (tail + arc + tail). flip mirrors in y about M/2."""
    r = H - TAIL
    f = (lambda p: (p[0], M - p[1])) if flip else (lambda p: p)
    sup = [(H, H), (0, H), (0, r)] + arc_pts(r, r, r, 180, 270, 24) + [(r, 0), (H, 0)]
    fac = ([(0, H), (0, r)] + arc_pts(r, r, r, 180, 270, 24) + [(r, 0), (H, 0), (H, -D), (r, -D)]
           + arc_pts(r, r, r + D, 270, 180, 24) + [(-D, r), (-D, H)])
    s.poly([f(p) for p in sup], SUPPORT)
    s.poly([f(p) for p in fac], FACADE_ALT)
    # end slots in the straight tails
    def es(c, inward, across):
        c2 = f(c)
        i2 = (inward[0], -inward[1]) if flip else inward
        end_slot(s, c2, i2, across)
    es((-D / 2, H), (0, -1), (1, 0))
    es((H, -D / 2), (-1, 0), (0, 1))
    a45 = 225
    c = (r + r * math.cos(math.radians(a45)), r + r * math.sin(math.radians(a45)))
    c = f(c)
    n = (math.cos(math.radians(a45)), math.sin(math.radians(a45)) * (-1 if flip else 1))
    t = (-n[1], n[0])
    face_slots(s, (c[0] - t[0] * 7, c[1] - t[1] * 7), (c[0] + t[0] * 7, c[1] + t[1] * 7), n, (7,))


def round_corner_3in():
    """C4: 6" corner = 3" rounded square + 3" x 3" square + standard half."""
    s = Sketch(-25, -25, M + 25, M + 25, "C4 3\" round corner: 12.5mm straight, then r = 63.7 arc; + 3\" square + half", 2)
    s.grid()
    rounded_corner_parts(s)
    s.rect(0, H, H, H, SUPPORT)
    s.rect(H, 0, H, M, SUPPORT)
    s.rect(-D, H, D, H, FACADE)
    s.rect(H, -D, H, D, FACADE)
    face_slots(s, (0, H), (0, M), (-1, 0), (1.5 * G,))
    face_slots(s, (H, 0), (M, 0), (0, -1), (1.5 * G,))
    s.text(H * 0.6, H * 0.6, "3\" rounded square", 5)
    s.text(H / 2, 1.5 * H, "3\" square", 6)
    s.text(1.5 * H, M * 0.7, "standard half", 6)
    s.text(-D - 2, H / 2 - 22, "arc facade", 5, "start")
    s.text(-D - 2, H / 2 - 28, "(12.5 tails)", 5, "start")
    s.text(-D / 2 - 8, 1.5 * H, "half", 5)
    s.text(1.5 * H, -D - 6, "half facade", 5)
    s.save("c4-round-corner-3in.svg")


def end_cap():
    """C5: 180° end cap = two 3" rounded squares + two arc facades."""
    s = Sketch(-40, -25, M + H + 10, M + 25, "C5 180° end cap: two 3\" rounded squares + two arc facades", 2)
    s.grid()
    rounded_corner_parts(s)
    rounded_corner_parts(s, flip=True)
    s.rect(H, 0, M, M, SUPPORT)
    s.rect(H, -D, M, D, FACADE)
    s.rect(H, M, M, D, FACADE)
    s.text(H / 2 + 6, H / 2 + 4, "rounded square", 5)
    s.text(H / 2 + 6, 1.5 * H - 4, "rounded square", 5)
    s.text(H + M / 2, M / 2, "straight run (standard support)", 6)
    s.text(-D - 2, H + 30, "2 × arc facade", 5, "start")
    s.save("c5-end-cap.svg")


def paving():
    s = Sketch(-8, -M / 2 - 8, M + 8, M + 8, "Paving on a curve: world-aligned octagons clipped to the tile", 2.4)
    s.defs.append(f'<clipPath id="disc"><polygon points="{s._pts([(0, 0)] + arc_pts(0, 0, M, 0, 90))}"/></clipPath>')
    s.defs.append(f'<clipPath id="strip"><rect x="0" y="{-M / 2}" width="{M}" height="{M / 2}"/></clipPath>')
    w = P - GROOVE
    k = w / (1 + math.sqrt(2)) / 2      # half side
    octo = [(w / 2, k), (k, w / 2), (-k, w / 2), (-w / 2, k), (-w / 2, -k), (-k, -w / 2), (k, -w / 2), (w / 2, -k)]
    dh = (P * (math.sqrt(2) - 1) - GROOVE) / math.sqrt(2)  # dot half-diagonal
    stones = []
    for i in range(-1, 13):
        for j in range(-7, 13):
            cx, cy = (i + 0.5) * P, (j + 0.5) * P
            stones.append(f'<polygon points="{s._pts([(cx + x, cy + y) for x, y in octo])}" style="fill:#e4e4e4;stroke:#666;stroke-width:0.3"/>')
            dx, dy = i * P, j * P
            stones.append(f'<polygon points="{s._pts([(dx + dh, dy), (dx, dy + dh), (dx - dh, dy), (dx, dy - dh)])}" style="fill:#5fae8f;stroke:#2f6b55;stroke-width:0.3"/>')
    base = "fill:#9a9a9a;stroke:#333;stroke-width:0.8"
    s.poly([(0, 0)] + arc_pts(0, 0, M, 0, 90), base)
    s.rect(0, -M / 2, M, M / 2, base)
    s.raw(f'<g clip-path="url(#disc)">{"".join(stones)}</g>')
    s.raw(f'<g clip-path="url(#strip)">{"".join(stones)}</g>')
    s.poly([(0, 0)] + arc_pts(0, 0, M, 0, 90), "fill:none;stroke:#000;stroke-width:1")
    s.rect(0, -M / 2, M, M / 2, "fill:none;stroke:#000;stroke-width:1")
    s.save("paving-on-curve.svg")


if __name__ == "__main__":
    outside("o1-corner-post.svg", "O1 corner post", "post")
    outside("o2-extended-end.svg", "O2 extended facade end", "extend")
    outside("o3-mitre.svg", "O3 mitred ends", "mitre")
    outside("o4-wrap.svg", "O4 L-shaped corner facade", "wrap")
    outside("o4b-wrap-full.svg", "O4b L facade with full-length legs", "wrap_full")
    post_detail()
    post_elevation()
    inside("i0-clash.svg", "Inside corner: the problem", "clash")
    inside("i1-shortened.svg", "I1 shortened facade", "short")
    inside("i2-mitre.svg", "I2 mitred ends", "mitre")
    inside("i3-wrap.svg", "I3 inside L facade", "wrap")
    inside("i3b-wrap-full.svg", "I3b inside L facade, full-length legs", "wrap_full")
    round_corner()
    sweep()
    fillet()
    round_corner_3in()
    end_cap()
    paving()
