// Walkway location pegs and holes (decision 19). Peg: short cylinder with a dome,
// prints upward. Hole: teardrop section so it prints without support when its
// axis is horizontal (tile printed on edge, decision 38); `up` is the direction
// that is up in print, given in the hole's local XY plane.

include <standard.scad>

module peg(at) {
    echo("PEG", at);
    translate(at) {
        translate([0, 0, -1]) cylinder(d = PEG_D, h = PEG_H - PEG_D / 2 + 1 + EPS, $fn = 48);
        translate([0, 0, PEG_H - PEG_D / 2]) intersection() {
            sphere(d = PEG_D, $fn = 48);
            translate([-PEG_D, -PEG_D, 0]) cube([2 * PEG_D, 2 * PEG_D, PEG_D]);
        }
    }
}

// Teardrop 2D section, apex toward +Y.
module teardrop2d(d) {
    hull() {
        circle(d = d, $fn = 48);
        translate([0, d / 2 * sqrt(2)]) square(0.01, center = true);
    }
}

// Hole negative opening on a z = at[2] face, going up (+z) by HOLE_DEPTH.
// Teardrop apex points along +Y of the use frame.
module peg_hole(at) {
    echo("HOLE", at);
    translate([at[0], at[1], at[2] - 1])
        linear_extrude(HOLE_DEPTH + 1) teardrop2d(HOLE_D);
}

// Socket negative opening downward on a z = at[2] underside, for parts printed
// with the socket axis vertical (support, riser). Straight for HOLE_DEPTH, then a
// 45° cone roof so it prints without support or a flat bridge.
module peg_socket(at) {
    echo("HOLE", at);
    translate([at[0], at[1], at[2] - 1]) {
        cylinder(d = HOLE_D, h = HOLE_DEPTH + 1, $fn = 48);
        translate([0, 0, HOLE_DEPTH + 1 - EPS])
            cylinder(d1 = HOLE_D, d2 = 0, h = HOLE_D / 2, $fn = 48);
    }
}
