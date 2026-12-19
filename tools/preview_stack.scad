// Colour preview of stacking with a riser (decisions 52-55).
// Left: support + walkway tile + facade. Right: support + riser + second-layer
// support + tile. explode = gap (mm) between stacked parts to show pegs/sockets.
//   xvfb-run -a openscad -o stack.png --imgsize=1600,1200 --viewall --autocenter \
//     --camera=0,0,0,60,0,320,0 -D explode=0 tools/preview_stack.scad
include <../core/standard.scad>
use <../parts/supports/support.scad>
use <../parts/tiles/tile.scad>
use <../parts/risers/riser.scad>
use <../parts/facades/facade.scad>

explode = 0;
H = SUPPORT_H_TALL;
GAP = 0.4;                       // visual joint between neighbours

// left column: support with a walkway tile and a facade in front
color("#6f6a64") support_tall_full();
color("#9b7f93") translate([0, 0, H + explode]) tile_full();
color("#5a4a56") translate([0, -FACADE_BODY - GAP, 0]) facade_tall_full_plain();

// right column: support, riser, second-layer support, tile
translate([MODULE + GAP, 0, 0]) {
    color("#6f6a64") support_tall_full();
    color("#c9a227") translate([0, 0, H + explode]) riser_full();
    color("#7d7770") translate([0, 0, H + RISER_H + 2 * explode]) support_tall_full();
    color("#9b7f93") translate([0, 0, 2 * H + RISER_H + 3 * explode]) tile_full();
    color("#5a4a56") translate([0, -FACADE_BODY - GAP, 0]) facade_tall_full_plain();
}

// 25 mm base with a 32 mm figure for scale on the left walkway
color("#2f3b3a") translate([MODULE / 2, MODULE / 3, H + TILE_T + explode]) {
    cylinder(d = 25, h = 3.5, $fn = 64);
    translate([0, 0, 3.5]) cylinder(d1 = 12, d2 = 8, h = 28, $fn = 32);
}
