// Joining edge of the 6.8mm floor tile (issue #109, decisions 143, 144 and 147): four pieces of one
// paving octagon, each with a pin hole and the seam's half groove filled over it. Two pairs, one per
// kind of joining edge on a tile printed standing up. Dots on the underside tell them apart:
//   1 = the tile's bottom and top edges
//   2 = its left and right edges
// Piece frame: joining edge y = 0, underside z = 0, paving up.

include <../../core/standard.scad>
use <../../core/pin.scad>
use <../../core/slot.scad>
use <../../hive/octagon_paving.scad>

THICK = 6.8;                                 // leaves MIN_FEATURE over the hole, paving included
HOLE_Z = MIN_FEATURE + PIN_HOLE_D / 2;       // and MIN_FEATURE under it
P = OCT_PITCH;
GAP = 5;
PINS = 4;
PIN_STEP = 5.5;
DOT = 0.8;                                   // radius and depth: a 45° cone prints any way up
DOT_STEP = 2.6;
DOT_ROW = 9.5;                               // behind the joining edge, clear of the hole

module edge_piece(dots = 0) difference() {
    union() {
        cube([P, P, THICK - OCT_GROOVE_D]);
        translate([0, 0, THICK - OCT_GROOVE_D - EPS])
            octagon_paving(P, P, P, OCT_GROOVE_W + 2 * EPS, OCT_GROOVE_D + EPS, OCT_DOT_DROP);
        translate([P / 2, 0, THICK - OCT_GROOVE_D - EPS])
            groove_fill(P, OCT_GROOVE_W + 2 * EPS, OCT_GROOVE_D + EPS);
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

// Paving faces the front on every piece.
module edge_test() {
    // joining edge on the bed, as at the bottom of a standing tile, and its partner facing up
    placed([[1,0,0,0],  [0,0,-1,THICK],          [0,1,0,0],  [0,0,0,1]]) edge_piece(1);
    placed([[-1,0,0,P], [0,0,-1,THICK + col(1)], [0,-1,0,P], [0,0,0,1]]) edge_piece(1);
    for (row = [0, 1])
        placed([[0,-1,0,P + col(1)], [0,0,-1,THICK + col(row)], [1,0,0,0], [0,0,0,1]]) edge_piece(2);
    for (i = [0 : PINS - 1])
        translate([i * PIN_STEP, col(2), 0]) pin();
}
