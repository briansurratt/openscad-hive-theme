// Preview: a mixed run of fluted facades, tall and low, on their supports with tiles (issue #14).
include <../core/standard.scad>
use <../parts/supports/support.scad>
use <../parts/tiles/tile.scad>
use <../parts/facades/facade.scad>

module at(x) translate([x, 0, 0]) children();
module front() translate([0, -FACADE_BODY, 0]) children();

color("#6f6a64") {
    support_tall_full();
    at(MODULE) support_tall_half();
    at(MODULE + HALF) support_low_full();
    at(2 * MODULE + HALF) support_low_half();
}
color("#b9b2a6") {
    translate([0, 0, SUPPORT_H_TALL]) { tile_full(); at(MODULE) tile_half(); }
    translate([MODULE + HALF, 0, SUPPORT_H_LOW]) { tile_full(); at(MODULE) tile_half(); }
}
color("#8a8f7a") front() {
    facade_tall_full_fluted();
    at(MODULE + HALF) facade_low_full_fluted();
}
color("#5f8f6a") front() {
    at(MODULE) facade_tall_half_fluted();
    at(2 * MODULE + HALF) facade_low_half_fluted();
}
