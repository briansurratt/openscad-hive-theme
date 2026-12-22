// Facade (design v2 §5.4): themed skin that clips onto the front of a support.
// Use frame = print frame (printed upright, decision 37): x in [0, L], front face
// y = 0, flat back y = FACADE_BODY (against the support), z from the table up to
// FACADE_H(h). Sub-patterns add relief in front of the body, at y < 0 (decision 32);
// catalogue.scad shifts those parts back onto the origin for printing.

include <../../core/standard.scad>
use <../../core/grid.scad>
use <../../core/slot.scad>
use <../supports/support.scad>
use <../../hive/flute.scad>

// Slot negatives shared by every pattern: back slots (matching the support's front slots)
// and on-edge end slots.
module facade_slots(L, h) {
    B = FACADE_BODY;
    for (z = support_rows(h), s = slot_positions(L))
        slot_at([s, B, z], [1, 0, 0], [0, -1, 0], [0, 0, 1]);
    for (z = END_SLOT_Z(h)) {
        slot_at([0, B / 2, z], [0, 0, 1], [1, 0, 0], [0, 1, 0], "edge");
        slot_at([L, B / 2, z], [0, 0, 1], [-1, 0, 0], [0, 1, 0], "edge");
    }
}

module plain_solid(L, h) cube([L, FACADE_BODY, FACADE_H(h)]);

// Fluted (decision 104): pointed flutes between ribs, under a cap band and over a base band.
// Ribs sit on the multiples of FLUTE_PITCH, so each end carries half a rib and any 3" step
// continues the pattern.
module fluted_solid(L, h) {
    H = FACADE_H(h);
    p = FLUTE_PITCH;
    sill = FLUTE_BAND_H + FLUTE_STEP;
    difference() {
        fluted_wall(L, H);
        for (i = [0 : round(L / p) - 1])
            translate([(i + 0.5) * p, -FLUTE_RIB_D, sill])
                flute(p - FLUTE_RIB_W, FLUTE_RIB_D, H - 2 * sill - MIN_FEATURE);
    }
}

// The wall before fluting: body, rib depth, and the two bands with 45° edges.
module fluted_wall(L, H) {
    sill = FLUTE_BAND_H + FLUTE_STEP;
    rotate([90, 0, 90]) linear_extrude(L) polygon([
        [FACADE_BODY, 0], [FACADE_BODY, H],
        [-FLUTE_RELIEF, H], [-FLUTE_RELIEF, H - FLUTE_BAND_H],
        [-FLUTE_RIB_D, H - sill], [-FLUTE_RIB_D, sill],
        [-FLUTE_RELIEF, FLUTE_BAND_H], [-FLUTE_RELIEF, 0]]);
}

module facade(L, h, pattern = "plain") {
    difference() {
        if (pattern == "plain") plain_solid(L, h);
        else if (pattern == "fluted") fluted_solid(L, h);
        else assert(false, str("unknown facade pattern: ", pattern));
        facade_slots(L, h);
    }
}

module facade_tall_full_plain() facade(MODULE, SUPPORT_H_TALL, "plain");
module facade_tall_half_plain() facade(HALF, SUPPORT_H_TALL, "plain");
module facade_low_full_plain()  facade(MODULE, SUPPORT_H_LOW, "plain");
module facade_low_half_plain()  facade(HALF, SUPPORT_H_LOW, "plain");

module facade_tall_full_fluted() facade(MODULE, SUPPORT_H_TALL, "fluted");
module facade_tall_half_fluted() facade(HALF, SUPPORT_H_TALL, "fluted");
module facade_low_full_fluted()  facade(MODULE, SUPPORT_H_LOW, "fluted");
module facade_low_half_fluted()  facade(HALF, SUPPORT_H_LOW, "fluted");
