// Snap pin and its hole (issue #109, decisions 134-137). The pin is split at both ends;
// the prongs squeeze together going in, then the hole's two bumps drop into the dimples
// on their flanks. The flat keys the pin and is the side it prints on.

include <standard.scad>
use <slot.scad>

// Height of the flat above the pin's axis.
function pin_flat() = PIN_H - PIN_D / 2;

// Frustum along +z: tip of radius PIN_TIP_R at z = 0, widening at 45°. The positive of a
// bump and the negative of a dimple.
module _pin_cone(h = 1.2) cylinder(r1 = PIN_TIP_R, r2 = PIN_TIP_R + h, h = h, $fn = 32);

// Print frame: lying on its flat, axis along y, at the origin.
module pin() {
    r = PIN_D / 2;
    c = PIN_CHAMFER;
    translate([r, 0, pin_flat()]) difference() {
        intersection() {
            rotate([-90, 0, 0]) rotate_extrude($fn = 96)
                polygon([[0, 0], [r - c, 0], [r, c], [r, PIN_L - c], [r - c, PIN_L], [0, PIN_L]]);
            translate([-PIN_D, -1, -pin_flat()]) cube([2 * PIN_D, PIN_L + 2, PIN_D + 1]);
        }
        for (m = [0, 1]) translate([0, m * PIN_L, 0]) mirror([0, m, 0]) {
            // split, with a round root so the prongs don't crack from a corner
            translate([0, 0, -PIN_D]) linear_extrude(2 * PIN_D) {
                translate([-PIN_SPLIT_W / 2, -1]) square([PIN_SPLIT_W, PIN_SPLIT_D - PIN_SPLIT_W / 2 + 1]);
                translate([0, PIN_SPLIT_D - PIN_SPLIT_W / 2]) circle(d = PIN_SPLIT_W, $fn = 32);
            }
            for (s = [-1, 1])
                translate([s * (r - PIN_DIMPLE), PIN_DIMPLE_END, 0]) rotate([0, s * 90, 0]) _pin_cone();
        }
    }
}

// D section of the hole, flat towards +y; grow widens it for the lead-in.
module _pin_hole_2d(grow = 0) {
    r = PIN_HOLE_D / 2 + grow;
    intersection() {
        circle(r = r, $fn = 96);
        translate([-r - 1, -r - 1]) square([2 * r + 2, r + 1 + pin_flat() + FIT_CLEARANCE + grow]);
    }
}

// Hole negative in its local frame: u = x across the prongs, v = y into the part, w = z.
module pin_hole_negative(bump) {
    into = [[1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1]];          // 2D x, y, extrusion -> u, w, v
    difference() {
        multmatrix(into) {
            linear_extrude(PIN_HOLE_DEPTH) _pin_hole_2d();
            hull() {
                translate([0, 0, -EPS]) linear_extrude(EPS) _pin_hole_2d(PIN_LEAD);
                translate([0, 0, PIN_LEAD]) linear_extrude(EPS) _pin_hole_2d();
            }
            translate([0, 0, -1]) linear_extrude(1) _pin_hole_2d(PIN_LEAD);
        }
        if (bump > 0) for (s = [-1, 1])
            translate([s * (PIN_HOLE_D / 2 - bump), PIN_L / 2 - PIN_DIMPLE_END, 0])
                rotate([0, s * 90, 0]) _pin_cone();
    }
}

// Place one pin hole, with slot_at()'s arguments and rules: o = mouth centre on the face,
// v points into the part. w is the side with the flat: up, as the part stands in use, so any
// two parts match and the flat is the only bridge in a part printed upright.
module pin_hole_at(o, u, v, w, bump = PIN_BUMP) {
    m = _tf();
    echo("PINHOLE", bump, o, u, v, w, _pt(m, o), _dir(m, u), _dir(m, v), _dir(m, w));
    multmatrix([[u[0], v[0], w[0], o[0]],
                [u[1], v[1], w[1], o[1]],
                [u[2], v[2], w[2], o[2]],
                [0, 0, 0, 1]])
        pin_hole_negative(bump);
}
