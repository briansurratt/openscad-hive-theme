// Flute: a vertical concave groove with a pointed head, as a negative to cut from a wall.
// Decision 104. Grid-agnostic and support-free printed upright.
//
// Local frame: x across the flute (centred on 0), y into the wall (0 at the wall's front),
// z up from the flute's sill. The section is a circular segment of chord w. Its depth grows
// evenly from d_sill at the sill to d where the head begins. On a wall that leans out by
// lean mm per mm of height (decision 106), the sections follow the wall's front.
//
// The head is a pointed arch that starts vertical and closes at 45°. Every section up the
// head is the full section scaled about the front centre by flute_scale(), so the whole
// negative is convex, and with d <= w/2 no part of the head is flatter than 45° on an
// upright wall. A lean tips the back of the head out a little further; its slope there is
// well under 45°, so a few degrees of lean still pass (tests/test_geometry.py checks).

FLUTE_ARC_N  = 16;      // segments across the flute
FLUTE_HEAD_N = 8;       // steps up the head
FLUTE_TIP    = 0.02;    // scale of the last section (a point would be degenerate)

// Height of the head: a pointed arch of half width w/2 reaching 45° at its tip.
function flute_head_h(w) = w / 2 / tan(22.5);

// Section scale where the head's arc has turned by a degrees (0 at the springing, 45 at the tip).
function flute_scale(a) = max(FLUTE_TIP, 1 - (1 - cos(a)) / (1 - cos(45)));

// Section at scale s, extended 1mm out of the wall so the cut is clean.
module flute_section(w, d, s) {
    r = (w * w / 4 + d * d) / (2 * d);
    half = asin(w / 2 / r);
    polygon(concat(
        [[w / 2 * s, -1], [-w / 2 * s, -1]],
        [for (i = [0 : FLUTE_ARC_N])
            let(t = -half + 2 * half * i / FLUTE_ARC_N)
            [r * sin(t) * s, (r * cos(t) - (r - d)) * s]]));
}

// w = width at the front, d = full depth, h = height from the sill to the tip.
module flute(w, d, h, d_sill = undef, lean = 0) {
    straight = h - flute_head_h(w);
    assert(d <= w / 2, "flute deeper than half its width: the head would overhang past 45°");
    assert(straight > 0, "flute too short for its head");
    hull() {
        flute_slice(w, is_undef(d_sill) ? d : d_sill, 1, 0, lean);
        for (i = [0 : FLUTE_HEAD_N])
            let(a = 45 * i / FLUTE_HEAD_N)
            flute_slice(w, d, flute_scale(a),
                        straight + flute_head_h(w) * sin(a) / sin(45) - 0.001, lean);
    }
}

// One thin section at height z, on the leaning front.
module flute_slice(w, d, s, z, lean)
    translate([0, -lean * z, z]) linear_extrude(0.001) flute_section(w, d, s);
