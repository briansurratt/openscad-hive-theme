// Preview: facade_low_full_plain on support_low_full and facade_low_half_plain on
// support_low_half, each with its tile, beside a tall full run for scale (issue #10).
include <../core/standard.scad>
use <../parts/supports/support.scad>
use <../parts/tiles/tile.scad>
use <../parts/facades/facade.scad>

color("#6f6a64") support_low_full();
color("#6f6a64") translate([MODULE, 0, 0]) support_low_half();
color("#b9b2a6") translate([0, 0, SUPPORT_H_LOW]) tile_full();
color("#b9b2a6") translate([MODULE, 0, SUPPORT_H_LOW]) tile_half();
color("#8a8f7a") translate([0, -FACADE_BODY, 0]) facade_low_full_plain();
color("#5f8f6a") translate([MODULE, -FACADE_BODY, 0]) facade_low_half_plain();
