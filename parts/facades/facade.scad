// Facade (design v2 §5.4): themed skin that clips onto the front of a support.
// Use frame = print frame (printed upright, decision 37): x in [0, L], front face
// y = 0, flat back y = FACADE_BODY (against the support), z from the table up to
// FACADE_H(h). Sub-patterns add relief in front of the body (decision 32).

include <../../core/standard.scad>
use <../../core/grid.scad>
use <../../core/slot.scad>
use <../supports/support.scad>

// Body with back slots (matching the support's front slots) and on-edge end slots.
module facade_body(L, h) {
    H = FACADE_H(h);
    B = FACADE_BODY;
    difference() {
        cube([L, B, H]);
        for (z = support_rows(h), s = slot_positions(L))
            slot_at([s, B, z], [1, 0, 0], [0, -1, 0], [0, 0, 1]);
        for (z = END_SLOT_Z(h)) {
            slot_at([0, B / 2, z], [0, 0, 1], [1, 0, 0], [0, 1, 0], "edge");
            slot_at([L, B / 2, z], [0, 0, 1], [-1, 0, 0], [0, 1, 0], "edge");
        }
    }
}

module facade(L, h, pattern = "plain") {
    if (pattern == "plain") facade_body(L, h);
    else assert(false, str("unknown facade pattern: ", pattern));
}

module facade_tall_full_plain() facade(MODULE, SUPPORT_H_TALL, "plain");
module facade_tall_half_plain() facade(HALF, SUPPORT_H_TALL, "plain");
module facade_low_full_plain()  facade(MODULE, SUPPORT_H_LOW, "plain");
module facade_low_half_plain()  facade(HALF, SUPPORT_H_LOW, "plain");
