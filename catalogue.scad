// Catalogue: the single entry point for rendering parts.
//   openscad -o out/floor_2x2.stl -D 'part="floor_2x2"' catalogue.scad
// Every part is rendered in its print orientation, sitting on the bed at the origin.

include <core/standard.scad>
use <parts/floors/floor.scad>
use <parts/walls/wall_straight.scad>
use <parts/test/fit_test.scad>

part = "floor_2x2"; // [floor_2x2, wall_straight_2, fit_test]

PARTS = ["floor_2x2", "wall_straight_2", "fit_test"];

// Print orientation per part. R1 parts all print as modelled:
//   floor_2x2       flat, top up
//   wall_straight_2 standing on its base edge (outer face toward -Y)
//   fit_test        as modelled
module print_orient(name) children();

module render_part(name) {
    print_orient(name) {
        if (name == "floor_2x2") floor_2x2();
        else if (name == "wall_straight_2") wall_straight_2();
        else if (name == "fit_test") fit_test();
        else assert(false, str("unknown part: ", name, " (known: ", PARTS, ")"));
    }
}

render_part(part);
