// Fit test plate (< 30 min, < 15 cm³). Print it, print 3 clips, then check:
//   * the two flat-slot coupons join with a clip (support, facade back, tile edges),
//   * the two on-edge-slot coupons join with a clip (facade ends),
//   * the hole coupon drops over the peg coupon (tile on support).
// Tune FIT_CLEARANCE in local.scad until clips hold firmly without forcing.
// Every coupon reproduces the real part's slot or hole orientation in print.

include <../../core/standard.scad>
use <../../core/slot.scad>
use <../../core/peg.scad>

FS = [18, 12.5, 10];     // flat-slot coupon
OE = [9, 12.5, 24];      // on-edge-slot coupon
PG = [12, 12, 4];        // peg coupon
HC = [12, 8, 12];        // hole coupon (stood on edge like the tile)
GAP = 5;

module flat_coupon(o) difference() {
    translate(o) cube(FS);
    slot_at(o + [FS[0] / 2, 0, SLOT_ROW_LOW], [1, 0, 0], [0, 1, 0], [0, 0, 1]);
}

module edge_coupon(o) difference() {
    translate(o) cube(OE);
    slot_at(o + [OE[0] / 2, 0, OE[2] / 2], [0, 0, 1], [0, 1, 0], [1, 0, 0], "edge");
}

module peg_coupon(o) {
    translate(o) cube(PG);
    peg(o + [PG[0] / 2, PG[1] / 2, PG[2]]);
}

// Hole opens on the coupon's +Y face (as the tile underside does in print) with the
// teardrop apex pointing up (+Z).
module hole_coupon(o) difference() {
    translate(o) cube(HC);
    c = o + [HC[0] / 2, HC[1], HC[2] / 2];
    echo("HOLE", c);
    translate(c + [0, 1, 0]) rotate([90, 0, 0])
        linear_extrude(HOLE_DEPTH + 1) teardrop2d(HOLE_D);
}

module fit_test() {
    x = [0, FS[0] + GAP, 2 * (FS[0] + GAP), 2 * (FS[0] + GAP) + OE[0] + GAP];
    flat_coupon([x[0], 0, 0]);
    flat_coupon([x[1], 0, 0]);
    edge_coupon([x[2], 0, 0]);
    edge_coupon([x[3], 0, 0]);
    peg_coupon([x[3] + OE[0] + GAP, 0, 0]);
    hole_coupon([x[3] + OE[0] + GAP + PG[0] + GAP, 0, 0]);
}
