// Walkway tile (design v2 §5.3), shared by both platform heights (decision 26).
// Modelled in its use frame (underside z = 0, paving up, x/y in [0, L] x [0, MODULE]);
// catalogue.scad stands it on its y = 0 edge for printing (decision 38), so use +Y is
// print-up: every overhang is checked in that orientation.

include <../../core/standard.scad>
use <../../core/grid.scad>
use <../../core/slot.scad>
use <../../core/peg.scad>
use <../../hive/octagon_paving.scad>

// Edge slots and peg holes shared by every paving style.
module tile_features(L, D) {
    z = SLOT_ROW_TILE;
    for (x = [PEG_INSET, L - PEG_INSET], y = [PEG_INSET, D - PEG_INSET])
        peg_hole([x, y, 0]);
    for (s = slot_positions(L)) {
        slot_at([s, 0, z], [1, 0, 0], [0, 1, 0], [0, 0, 1]);
        slot_at([s, D, z], [1, 0, 0], [0, -1, 0], [0, 0, 1]);
    }
    for (s = slot_positions(D)) {
        slot_at([0, s, z], [0, 1, 0], [1, 0, 0], [0, 0, 1]);
        slot_at([L, s, z], [0, 1, 0], [-1, 0, 0], [0, 0, 1]);
    }
}

// Walkway tile: octagon-and-dot paving running edge to edge (decisions 46-50, no raised
// border), stone tops at TILE_T so the walkway height is unchanged.
module tile(L) {
    D = MODULE;
    difference() {
        union() {
            cube([L, D, TILE_T - OCT_GROOVE_D]);
            translate([0, 0, TILE_T - OCT_GROOVE_D - EPS])
                octagon_paving(L, D, OCT_PITCH, OCT_GROOVE_W + 2 * EPS, OCT_GROOVE_D + EPS, OCT_DOT_DROP);
        }
        tile_features(L, D);
    }
}

module tile_full() tile(MODULE);
module tile_half() tile(HALF);
