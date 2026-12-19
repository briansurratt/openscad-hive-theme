// Push-fit clip slot (decision 29), shape measured from the reference system.
//
// Local slot frame: u = across the mouth, v = depth into the part (v = 0 on the
// face), w = slot height. A "flat" slot has w vertical; an "edge" slot (turned on
// edge, decision 15) has u vertical.
//
// Parts place slots with slot_at(); never wrap it in translate()/rotate(),
// because it echoes its own position for the tests in both the part's use frame
// and the print frame ($print_tf, set by catalogue.scad).

include <standard.scad>

// Half-width profile (v, half-width) from the face inward.
function slot_profile() = [
    [-1,              SLOT_MOUTH_W / 2],
    [SLOT_MOUTH_D,    SLOT_MOUTH_W / 2],
    [SLOT_MOUTH_D,    SLOT_TAPER_W / 2],
    [SLOT_NECK_D,     SLOT_NECK_W / 2],
    [SLOT_DETENT_D0,  SLOT_DETENT_W / 2],
    [SLOT_DETENT_D1,  SLOT_DETENT_W / 2],
    [SLOT_DETENT_D1,  SLOT_NECK_W / 2],
    [SLOT_D,          SLOT_NECK_W / 2],
];

function _mirror_poly(p) = concat(
    [for (q = p) [-q[1], q[0]]],
    [for (i = [len(p) - 1 : -1 : 0]) [p[i][1], p[i][0]]]);

// Slot negative in its local frame (u, v, w) = (x, y, z).
module slot_negative() {
    translate([0, 0, -SLOT_H / 2])
        linear_extrude(SLOT_H) polygon(_mirror_poly(slot_profile()));
}

function _tf() = is_undef($print_tf) ? [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]] : $print_tf;
function _pt(m, p) = let(r = m * [p[0], p[1], p[2], 1]) [r[0], r[1], r[2]];
function _dir(m, d) = let(r = m * [d[0], d[1], d[2], 0]) [r[0], r[1], r[2]];

// Place one slot negative. o = mouth centre on the face, u/v/w = unit axes in the
// part's use frame (v points into the part). kind = "flat" or "edge".
module slot_at(o, u, v, w, kind = "flat") {
    m = _tf();
    echo("SLOT", kind, o, u, v, w, _pt(m, o), _dir(m, u), _dir(m, v), _dir(m, w));
    multmatrix([[u[0], v[0], w[0], o[0]],
                [u[1], v[1], w[1], o[1]],
                [u[2], v[2], w[2], o[2]],
                [0, 0, 0, 1]])
        slot_negative();
}
