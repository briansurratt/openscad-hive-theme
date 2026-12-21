// Preview: support_low_3x3 beside support_low_full, in front of support_low_half and
// beside support_tall_3x3 (issue #58).
include <../core/standard.scad>
use <../parts/supports/support.scad>
use <../parts/tiles/tile.scad>

color("#6f6a64") support_low_full();
color("#7d7770") translate([MODULE, 0, 0]) support_low_3x3();
color("#6f6a64") translate([MODULE, HALF, 0]) support_low_half();
color("#6f6a64") translate([MODULE + HALF, 0, 0]) support_tall_3x3();
color("#b9b2a6") translate([0, 0, SUPPORT_H_LOW]) tile_full();
