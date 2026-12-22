// Preview: two parts joined by a snap pin, cut level through the pin's axis and seen from
// above (issue #109). The bumps sit in the pin's dimples.
include <../core/standard.scad>
use <../core/pin.scad>

module below() intersection() {
    children();
    translate([-50, -50, -100]) cube(100);
}

color("#8a8f7a") below() difference() {
    translate([-6, 0, -5]) cube([12, 6, 10]);
    pin_hole_at([0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]);
}
color("#b9b2a6") below() difference() {
    translate([-6, -6, -5]) cube([12, 6, 10]);
    pin_hole_at([0, 0, 0], [1, 0, 0], [0, -1, 0], [0, 0, 1]);
}
// flat up, as in use
color("#d98a1f") below() translate([-PIN_D / 2, PIN_L / 2, PIN_H - PIN_D / 2]) rotate([180, 0, 0]) pin();
