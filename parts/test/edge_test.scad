// Joining edge of the 6.8mm floor tile (issue #109, decisions 143 and 144): six pieces of one
// paving octagon, each with a pin hole under the seam's half groove, where only 0.6mm is left.
// Three pairs, one per way a joining edge can print. Dots on the underside tell them apart:
//   none = flat, paving up
//   1    = standing on edge, joints at the bottom and top
//   2    = standing on edge, joints at the sides
// Piece frame: joining edge y = 0, underside z = 0, paving up.

include <../../core/standard.scad>
use <../../core/pin.scad>
use <../../core/slot.scad>
use <../../hive/octagon_paving.scad>

THICK = 6.8;                                 // leaves MIN_FEATURE over the hole, paving included
HOLE_Z = MIN_FEATURE + PIN_HOLE_D / 2;       // and MIN_FEATURE under it
P = OCT_PITCH;
GAP = 5;
PINS = 6;
PIN_STEP = 5.5;
DOT = 0.8;                                   // radius and depth: a 45° cone prints any way up
DOT_STEP = 2.6;
DOT_ROW = 9.5;                               // behind the joining edge, clear of the hole

module edge_piece(dots = 0) difference() {
    union() {
        cube([P, P, THICK - OCT_GROOVE_D]);
        translate([0, 0, THICK - OCT_GROOVE_D - EPS])
            octagon_paving(P, P, P, OCT_GROOVE_W + 2 * EPS, OCT_GROOVE_D + EPS, OCT_DOT_DROP);
    }
    pin_hole_at([P / 2, 0, HOLE_Z], [1, 0, 0], [0, 1, 0], [0, 0, 1]);
    if (dots > 0) for (i = [0 : dots - 1])
        translate([P / 2 + (i - (dots - 1) / 2) * DOT_STEP, DOT_ROW, -EPS])
            cylinder(r1 = DOT + EPS, r2 = 0, h = DOT + EPS, $fn = 24);
}

// Moves a piece and keeps the print frame its pin hole echoes in step.
module placed(m) {
    $print_tf = _tf() * m;
    multmatrix(m) children();
}

function col(i) = i * (P + GAP);

module edge_test() {
    for (row = [0, 1]) {
        placed([[1,0,0,0],      [0,1,0,col(row)], [0,0,1,0], [0,0,0,1]]) edge_piece();
        placed([[0,1,0,col(2)], [0,0,1,col(row)], [1,0,0,0], [0,0,0,1]]) edge_piece(2);
    }
    // joining edge on the bed, as at the bottom of a standing tile, and its partner facing up
    placed([[1,0,0,col(1)], [0,0,-1,THICK],  [0,1,0,0],  [0,0,0,1]]) edge_piece(1);
    placed([[1,0,0,col(1)], [0,0,1,col(1)],  [0,-1,0,P], [0,0,0,1]]) edge_piece(1);
    for (i = [0 : PINS - 1])
        translate([i * PIN_STEP, col(2), 0]) pin();
}
