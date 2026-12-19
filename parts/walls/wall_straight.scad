// Straight rampart wall. Stands on the floor tile surface, inside the tile edge,
// with its outer face (local y = 0) flush with the grid edge (decision 7).
// OpenLOCK ports are on the outer face only: an end port's 18 mm chamber would
// break through an 18 mm wall (see decision log, R1 implementation decisions).
// Plain face in R1; fluting, panels and arches arrive in R2.

include <../../core/standard.scad>
use <../../core/openlock.scad>

// n cells long, height WALL_H_TALL or WALL_H_SHORT.
module wall_straight(n, h = WALL_H_TALL) {
    difference() {
        cube([n * GRID, WALL_T, h]);
        openlock_ports_rect(n, 1, ["S"]);
    }
}

module wall_straight_2() wall_straight(2, WALL_H_TALL);
