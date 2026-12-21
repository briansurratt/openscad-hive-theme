// Preview: support_tall_3x3 beside support_tall_full and in front of support_tall_half (issue #57).
include <../core/standard.scad>
use <../parts/supports/support.scad>
use <../parts/tiles/tile.scad>

color("#6f6a64") support_tall_full();
color("#7d7770") translate([MODULE, 0, 0]) support_tall_3x3();
color("#6f6a64") translate([MODULE, HALF, 0]) support_tall_half();
color("#b9b2a6") translate([0, 0, SUPPORT_H_TALL]) tile_full();
