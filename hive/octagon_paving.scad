// Octagon-and-dot paving (truncated square tiling, 4.8.8) for the walkway tile top.
// Decisions 46-50; background in docs/explore-octagon-paving.md.
//
// Tiling on a square lattice of pitch p:
//   octagon  = regular, across-flats p, side s = p (sqrt(2) - 1)
//   dot      = square rotated 45°, side s, centred on lattice cell corners
// Grooves of top width w run centred on every tiling edge, so a stone's top is the tiling
// cell inset by w/2:
//   octagon stone across-flats = p - w        dot stone side = s - w
// Each stone is a 45° frustum of height h (its top polygon over the same polygon offset out
// by h), so the groove flanks are 45° and, when w > 2 d, the groove has a flat floor of width
// w - 2 d. No flank is ever steeper than 45°, so there is no overhang beyond 45° in any print
// orientation (worst case exactly 45°, edges parallel to the print bed).
//
// Phase: lattice centres at (p/2 + i p, p/2 + j p) from the tile origin. With p dividing the
// tile size, every tile edge runs along groove centre lines and through dot centres, so two
// tiles side by side complete each other's half grooves and half dots (seamless joint).

SQ2M1 = sqrt(2) - 1;

// Regular octagon, across-flats af, flats parallel to the axes.
module octagon2d(af) {
    r = af / 2 / cos(22.5);
    rotate(22.5) circle(r = r, $fn = 8);
}

// Square rotated 45° (a diamond), side a.
module dot2d(a) rotate(45) square(a, center = true);

// 45° frustum stone: top polygon (child 0, at z = h) over the same polygon offset by h at z = 0.
module frustum(h) {
    hull() {
        translate([0, 0, h - 0.001]) linear_extrude(0.001) children(0);
        linear_extrude(0.001) offset(delta = h) children(0);
    }
}

// Paving relief: stones standing on z = 0 (the groove floor), octagon tops at z = d and dot
// tops at z = d - dot_drop, clipped to [0, L] x [0, D].
//   p = lattice pitch, w = groove width at the tops, d = groove depth, dot_drop = dot inset.
module octagon_paving(L, D, p, w, d, dot_drop = 0) {
    s = p * SQ2M1;
    assert(w >= 2 * d - 1e-6, "groove width must be >= 2 x depth (45° flanks)");
    assert(s - w > 0, "groove too wide for this pitch: dots vanish");
    assert(dot_drop < d, "dots must stand above the groove floor");
    nx = ceil(L / p);
    ny = ceil(D / p);
    intersection() {
        cube([L, D, d + 1]);
        union() {
            for (i = [0 : nx - 1], j = [0 : ny - 1])
                translate([p / 2 + i * p, p / 2 + j * p, 0])
                    frustum(d) octagon2d(p - w);
            for (i = [0 : nx], j = [0 : ny])
                translate([i * p, j * p, 0])
                    frustum(d - dot_drop) dot2d(s - w);
        }
    }
}

// Fills the half groove along a tile edge in front of one octagon, so there is plastic over a
// pin hole there (decision 147). It carries the octagon's flat side on to the tile edge, with the
// same 45° flanks. Local frame: centred on the octagon, tile edge at y = 0, groove floor at z = 0.
module groove_fill(p, w, d) {
    side = (p - w) * SQ2M1 + 0.1;       // a hair wider, so its corners cross the octagon's flanks cleanly
    intersection() {
        frustum(d) translate([-side / 2, 0]) square([side, w]);
        translate([-p / 2, 0, 0]) cube([p, p / 2, d + 1]);
    }
}
