// Top-down colour preview of the walkway tile with a 25mm base for scale.
//   xvfb-run -a openscad -o tile.png -D pair=true --imgsize=1600,820 --viewall --autocenter \
//     --projection=o --camera=0,0,0,0,0,0,500 tools/preview_tile.scad
include <../core/standard.scad>
use <../parts/tiles/tile.scad>
pair = false;
color("#9b7f93") tile_full();
if (pair) color("#8f7487") translate([MODULE + 0.4, 0, 0]) tile_full();
// 25 mm round base for scale, centred on the octagon nearest (2", 2")
c = (floor(2 * GRID / OCT_PITCH) + 0.5) * OCT_PITCH;
color("#2f3b3a") translate([c, c, TILE_T]) cylinder(d = 25, h = 3.5, $fn = 64);
