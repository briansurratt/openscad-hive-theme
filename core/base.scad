// OpenForge-style base: an nx × ny cell slab BASE_H tall with an OpenLOCK port
// centred on each cell along the chosen edges.

include <standard.scad>
use <openlock.scad>

// Solid base block (no ports). Ports are cut by the caller after any material
// is added on top, so the slot roofs stay at SLOT_ROOF_Z.
module openforge_base_solid(nx, ny) cube([nx * GRID, ny * GRID, BASE_H]);

// Base with ports cut.
module openforge_base(nx, ny, sides = ["S", "N", "W", "E"]) {
    difference() {
        openforge_base_solid(nx, ny);
        openlock_ports_rect(nx, ny, sides);
    }
}
