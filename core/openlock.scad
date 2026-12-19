// OpenLOCK side-port (clip slot) negatives, drawn natively (decisions 9, 13).
//
// Local slot frame: the mouth is centred on the origin, on the part's face;
// the slot runs into the part along +Y; z = 0 is the bottom of the part.
//
// SOURCE for every dimension below: caitlynb/OpenSCAD-OpenLock, OpenLock.scad,
// module clipcut() (https://github.com/caitlynb/OpenSCAD-OpenLock, 2017).
// Printable Scenery does not publish the slot dimensions as text (they ship
// them only as template STLs). That repo predates OpenLOCK clip 5.4
// (Sep 2018), and PS describes 5.4 as cross-compatible with earlier ports,
// but none of these numbers is confirmed against the 5.4 template, so every
// one is marked UNVERIFIED. The R1 fit_test print is the verification step.

include <standard.scad>

SLOT_Z0          = 1.4;    // UNVERIFIED  cutoutstartz: neck floor above part bottom
SLOT_NECK_H      = 4.2;    // UNVERIFIED  cutoutheight
SLOT_ROOF_Z      = SLOT_Z0 + SLOT_NECK_H;   // 5.6, roof of neck and chamber
SLOT_MOUTH_W     = 14;     // UNVERIFIED  cutoutwide1: width at the face
SLOT_MOUTH_D     = 2;      // UNVERIFIED  cutoutdeep1: straight lead-in depth
SLOT_TAPER_W     = 12;     // UNVERIFIED  cutoutwide2: width after the lead-in step
SLOT_NECK_W      = 10;     // UNVERIFIED  cutoutwide3: narrowest neck width
SLOT_TAPER_D     = 5;      // UNVERIFIED  cutoutdeep3: depth where the taper ends
SLOT_CHAMBER_Y0  = 6.0;    // UNVERIFIED  8.35 − 4.7/2: chamber near wall
SLOT_CHAMBER_D   = 4.7;    // UNVERIFIED  chamber depth
SLOT_CHAMBER_W   = 18;     // UNVERIFIED  chamber width (clip head)
SLOT_CHAMBER_IW  = 14;     // UNVERIFIED  inner chamber relief width
SLOT_RELIEF      = 0.2;    // UNVERIFIED  inner relief one layer above the roof
SLOT_DEPTH       = SLOT_CHAMBER_Y0 + SLOT_CHAMBER_D;   // 10.7 from the face
SLOT_MAX_BRIDGE  = SLOT_MOUTH_W;   // widest unsupported roof span (design §6 exception)

// Clearance delta: the source dims already include ~0.2 mm of play, so the
// default FIT_CLEARANCE reproduces them exactly; tuning moves every surface.
function _slot_c() = FIT_CLEARANCE - FIT_CLEARANCE_BASELINE;

// One slot negative in the local slot frame.
module openlock_slot() {
    c = _slot_c();
    // Neck: lead-in, step, taper, straight run into the chamber.
    translate([0, 0, SLOT_Z0 - c])
        linear_extrude(SLOT_NECK_H + 2 * c)
            offset(delta = c)
                polygon([
                    [-SLOT_MOUTH_W / 2, -2],
                    [-SLOT_MOUTH_W / 2, SLOT_MOUTH_D],
                    [-SLOT_TAPER_W / 2, SLOT_MOUTH_D],
                    [-SLOT_NECK_W / 2, SLOT_TAPER_D],
                    [-SLOT_NECK_W / 2, SLOT_CHAMBER_Y0 + EPS],
                    [ SLOT_NECK_W / 2, SLOT_CHAMBER_Y0 + EPS],
                    [ SLOT_NECK_W / 2, SLOT_TAPER_D],
                    [ SLOT_TAPER_W / 2, SLOT_MOUTH_D],
                    [ SLOT_MOUTH_W / 2, SLOT_MOUTH_D],
                    [ SLOT_MOUTH_W / 2, -2],
                ]);
    // Chamber: open to the bottom so it prints without support.
    translate([-SLOT_CHAMBER_W / 2 - c, SLOT_CHAMBER_Y0 - c, -1])
        cube([SLOT_CHAMBER_W + 2 * c, SLOT_CHAMBER_D + 2 * c, SLOT_ROOF_Z + c + 1]);
    // Inner relief, one layer higher.
    translate([-SLOT_CHAMBER_IW / 2 - c, SLOT_CHAMBER_Y0 - c, -1])
        cube([SLOT_CHAMBER_IW + 2 * c, SLOT_CHAMBER_D + 2 * c,
              SLOT_ROOF_Z + SLOT_RELIEF + c + 1]);
}

// Place one slot whose mouth is at [x, y] on the part's face, pointing into the
// part at angle `rot` (0 = +Y, 90 = −X, 180 = −Y, 270 = +X). Echoes for tests.
// $origin: set by a parent that translates a sub-part (e.g. the fit test plate),
// so the echoed position is in the rendered part's frame.
module openlock_port(x, y, rot) {
    o = is_undef($origin) ? [0, 0, 0] : $origin;
    echo("OPENLOCK_SLOT", [x + o[0], y + o[1], o[2]], rot);
    translate([x, y, 0]) rotate([0, 0, rot]) openlock_slot();
}

// One port per cell along the chosen edges of an nx × ny cell rectangle whose
// corner is at the origin. sides: any of "S" (y=0), "N", "W" (x=0), "E".
module openlock_ports_rect(nx, ny, sides = ["S", "N", "W", "E"]) {
    W = nx * GRID;
    L = ny * GRID;
    for (s = sides) {
        if (s == "S") for (i = [0 : nx - 1]) openlock_port((i + 0.5) * GRID, 0, 0);
        if (s == "N") for (i = [0 : nx - 1]) openlock_port((i + 0.5) * GRID, L, 180);
        if (s == "W") for (j = [0 : ny - 1]) openlock_port(0, (j + 0.5) * GRID, 270);
        if (s == "E") for (j = [0 : ny - 1]) openlock_port(W, (j + 0.5) * GRID, 90);
    }
}
