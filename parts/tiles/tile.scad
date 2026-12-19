// Walkway tile (design v2 §5.3), shared by both platform heights (decision 26).
// Modelled in its use frame (underside z = 0, paving up, x/y in [0, L] x [0, MODULE]);
// catalogue.scad stands it on its y = 0 edge for printing (decision 38), so use +Y is
// print-up: every overhang is checked in that orientation.

include <../../core/standard.scad>
use <../../core/grid.scad>
use <../../core/slot.scad>
use <../../core/peg.scad>

// Chamfered (45°) recess for the slab field, leaving a raised border band.
module paving_recess(L, D) {
    b = PAVE_BORDER_W;
    r = PAVE_RECESS;
    hull() {
        translate([b + r, b + r, TILE_T - r]) cube([L - 2 * (b + r), D - 2 * (b + r), EPS]);
        translate([b, b, TILE_T]) cube([L - 2 * b, D - 2 * b, 1]);
    }
}

// V-grooves (45° flanks) between slabs inside the field.
module paving_grooves(L, D) {
    b = PAVE_BORDER_W + PAVE_RECESS;
    zf = TILE_T - PAVE_RECESS;
    g = PAVE_GROOVE;
    // Grooves running along use Y (vertical in print): their ends taper at 45° so the
    // top end is not a flat ceiling when the tile prints on edge.
    for (x = [PAVE_PITCH : PAVE_PITCH : L - PAVE_PITCH / 2]) hull() {
        translate([x, b, zf]) rotate([-90, 0, 0])
            linear_extrude(D - 2 * b) rotate(45) square(g * sqrt(2), center = true);
        for (y = [b - g, D - b + g]) translate([x, y, zf]) cube(EPS, center = true);
    }
    for (y = [PAVE_PITCH : PAVE_PITCH : D - PAVE_PITCH / 2])
        translate([b, y, zf]) rotate([0, 90, 0])
            linear_extrude(L - 2 * b) rotate(45) square(g * sqrt(2), center = true);
}

module tile(L) {
    D = MODULE;
    z = SLOT_ROW_TILE;
    difference() {
        cube([L, D, TILE_T]);
        paving_recess(L, D);
        paving_grooves(L, D);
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
}

module tile_full() tile(MODULE);
