// Preview: facade_tall_half_plain on the front of support_tall_half, beside a full
// facade on support_tall_full, each with its tile (issue #9).
include <../core/standard.scad>
use <../parts/supports/support.scad>
use <../parts/tiles/tile.scad>
use <../parts/facades/facade.scad>

color("#6f6a64") support_tall_full();
color("#6f6a64") translate([MODULE, 0, 0]) support_tall_half();
color("#b9b2a6") translate([0, 0, SUPPORT_H_TALL]) tile_full();
color("#b9b2a6") translate([MODULE, 0, SUPPORT_H_TALL]) tile_half();
color("#8a8f7a") translate([0, -FACADE_BODY, 0]) facade_tall_full_plain();
color("#5f8f6a") translate([MODULE, -FACADE_BODY, 0]) facade_tall_half_plain();
