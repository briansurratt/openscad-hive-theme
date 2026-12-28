// Preview: two 6.8mm tile edge pieces joined by a snap pin, cut along the pin's axis and seen
// from the side (issue #109, decisions 143 and 147). The seam groove
// is filled over the pin. cut = false shows the whole joint.
include <../core/standard.scad>
use <../core/pin.scad>
use <../parts/test/edge_test.scad>

cut = true;
Z = MIN_FEATURE + PIN_HOLE_D / 2;

// Keeps x >= at; the parts are cut a hair apart, as faces in one plane share a colour in preview.
module beyond(at) render() intersection() {
    children();
    translate([cut ? at : -50, -50, -50]) cube(100);
}

color("#8a8f7a") beyond(OCT_PITCH / 2) edge_piece();
color("#b9b2a6") beyond(OCT_PITCH / 2 - 0.02) translate([OCT_PITCH, 0, 0]) rotate([0, 0, 180]) edge_piece();
color("#d98a1f") beyond(OCT_PITCH / 2 - 0.04)
    translate([OCT_PITCH / 2 - PIN_D / 2, PIN_L / 2, Z + PIN_H - PIN_D / 2]) rotate([180, 0, 0]) pin();
