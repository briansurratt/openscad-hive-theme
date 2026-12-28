// Pin test plate (issue #109, decision 141): five pairs of small blocks, one pair per bump
// height, and enough pins for all of them plus spares. The holes lie as they would in the
// back of a facade. Dots on top tell the pairs apart: none = no bump, 4 = the highest.

include <../../core/standard.scad>
use <../../core/pin.scad>

BUMPS = [0, 0.25, 0.3, 0.4, 0.5];
BLOCK = [10, 8, 10];     // 8 deep, like the proposed thin facade
GAP = 5;
PINS = 12;
PIN_STEP = 5.5;
DOT = [1.4, 0.8];        // diameter, depth
DOT_STEP = 2.2;
DOT_ROW = 5.75;          // behind the joint face, clear of the hole

module pin_block(o, n) difference() {
    translate(o) cube(BLOCK);
    pin_hole_at(o + [BLOCK[0] / 2, 0, BLOCK[2] / 2], [1, 0, 0], [0, 1, 0], [0, 0, 1], BUMPS[n]);
    if (n > 0) for (i = [0 : n - 1])
        translate(o + [BLOCK[0] / 2 + (i - (n - 1) / 2) * DOT_STEP, DOT_ROW, BLOCK[2] - DOT[1]])
            cylinder(d = DOT[0], h = DOT[1] + 1, $fn = 24);
}

module pin_test() {
    for (n = [0 : len(BUMPS) - 1], row = [0, 1])
        pin_block([n * (BLOCK[0] + GAP), row * (BLOCK[1] + GAP), 0], n);
    for (i = [0 : PINS - 1])
        translate([i * PIN_STEP, 2 * (BLOCK[1] + GAP), 0]) pin();
}
