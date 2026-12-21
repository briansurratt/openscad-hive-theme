// Preview: support_tall_half beside support_tall_full, each with its tile (issue #6).
include <../core/standard.scad>
use <../parts/supports/support.scad>
use <../parts/tiles/tile.scad>

color("#6f6a64") support_tall_full();
color("#7d7770") translate([MODULE, 0, 0]) support_tall_half();
color("#b9b2a6") translate([0, 0, SUPPORT_H_TALL]) tile_full();
color("#c4bdb1") translate([MODULE, 0, SUPPORT_H_TALL]) tile_half();
