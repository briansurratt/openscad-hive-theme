// The system's own clip (decision 29): two mirror-image halves, each the slot
// profile shrunk by FIT_CLEARANCE on every side. Its neck sits in the slot's
// detent; the wider tip snaps past the detent going in. Prints flat.

include <standard.scad>
use <slot.scad>

function _clip_half() = let(c = FIT_CLEARANCE) [
    [0,                    SLOT_MOUTH_W / 2 - c],
    [SLOT_MOUTH_D - c,     SLOT_MOUTH_W / 2 - c],
    [SLOT_MOUTH_D - c,     SLOT_TAPER_W / 2 - c],
    [SLOT_NECK_D,          SLOT_NECK_W / 2 - c],
    [SLOT_DETENT_D0,       SLOT_DETENT_W / 2 - c],
    [SLOT_DETENT_D1,       SLOT_DETENT_W / 2 - c],
    [SLOT_DETENT_D1,       SLOT_NECK_W / 2 - c],
    [SLOT_D - c,           SLOT_NECK_W / 2 - c],
];

// Clip centred on the joint plane (y = 0), extending SLOT_D - c into each part.
module clip_shape() {
    h = _clip_half();
    pts = concat(
        [for (q = h) [ q[1],  q[0]]],
        [for (i = [len(h) - 1 : -1 : 0]) [-h[i][1],  h[i][0]]],
        [for (i = [1 : len(h) - 1]) [-h[i][1], -h[i][0]]],
        [for (i = [len(h) - 1 : -1 : 1]) [ h[i][1], -h[i][0]]]);
    echo("CLIP_NECK_W", SLOT_DETENT_W - 2 * FIT_CLEARANCE);
    linear_extrude(SLOT_H - 2 * FIT_CLEARANCE) polygon(pts);
}
