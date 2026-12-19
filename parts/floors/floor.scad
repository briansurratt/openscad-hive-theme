// Square floor tiles: OpenForge base + stone top + raised border band for
// painting (decision 11). Plain stone face in R1; Hive surface detail is R2+.

include <../../core/standard.scad>
use <../../core/openlock.scad>
use <../../core/base.scad>

// nx × ny cell floor tile. `sides` chooses which edges get OpenLOCK ports.
module floor_tile(nx, ny, sides = ["S", "N", "W", "E"]) {
    W = nx * GRID;
    L = ny * GRID;
    difference() {
        union() {
            openforge_base_solid(nx, ny);
            // stone top
            translate([0, 0, BASE_H - EPS]) cube([W, L, FLOOR_TOP_T + EPS]);
            // raised border band (vertical sides, so no overhang)
            translate([0, 0, FLOOR_H - EPS])
                difference() {
                    cube([W, L, BORDER_H + EPS]);
                    translate([BORDER_W, BORDER_W, -1])
                        cube([W - 2 * BORDER_W, L - 2 * BORDER_W, BORDER_H + 2]);
                }
        }
        openlock_ports_rect(nx, ny, sides);
    }
}

module floor_2x2() floor_tile(2, 2);
