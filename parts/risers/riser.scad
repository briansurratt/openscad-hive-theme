// Riser: open square ring with the support's footprint (decisions 52-55).
// Stacks on a support in place of a walkway tile so a second-layer support can
// sit on it, level (+0.25) with a neighbouring walkway. Sockets underneath take
// the lower support's pegs; pegs on top go into the upper support's sockets.
// No clip slots (decision 55). Prints flat as used.
// Use frame = print frame: footprint x, y in [0, L] x [0, MODULE], underside z = 0.

include <../../core/standard.scad>
use <../../core/peg.scad>

module riser(L, H = RISER_H) {
    D = MODULE;
    corners = [for (x = [PEG_INSET, L - PEG_INSET], y = [PEG_INSET, D - PEG_INSET]) [x, y]];
    difference() {
        linear_extrude(H) difference() {
            square([L, D]);
            translate([FRAME_T, FRAME_T]) square([L - 2 * FRAME_T, D - 2 * FRAME_T]);
        }
        for (c = corners) peg_socket([c[0], c[1], 0]);
    }
    for (c = corners) peg([c[0], c[1], H]);
}

module riser_full() riser(MODULE);
