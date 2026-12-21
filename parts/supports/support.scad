// Support: unthemed open frame that carries the walkway tile and takes clip-on
// facades (design v2 §5.2). Like the reference: bottom ring, corner posts, top
// corner pieces with 45° gussets, and diagonal braces on each open side.
// Use frame = print frame: footprint x, y in [0, len] x [0, depth], front face y = 0.

include <../../core/standard.scad>
use <../../core/grid.scad>
use <../../core/slot.scad>
use <../../core/peg.scad>

// Braces and gussets only where there is room between the bottom ring and the top
// pieces. The 1" low support is just ring + top pieces: a ring frame (decision 94).
function support_braced(H) = H - RING_H - TOP_H > FRAME_T;

// 2D side profile (s along the side, z up) for a side of length L and height H.
module support_side_profile(L, H) {
    T = FRAME_T;
    zt = H - TOP_H;
    braced = support_braced(H);
    union() {
        square([L, RING_H]);                                   // bottom ring
        square([T, H]);                                        // corner posts
        translate([L - T, 0]) square([T, H]);
        for (m = [0, 1]) mirror_s(m, L) {
            translate([0, zt]) square([min(TOP_LEN, L / 2), TOP_H]);   // top corner piece
            if (braced) {
                // 45° gusset under the top piece
                g = min(TOP_LEN, L / 2) - T;
                polygon([[T - EPS, zt + EPS], [T + g + EPS, zt + EPS], [T - EPS, zt - g - 2 * EPS]]);
                // 45° diagonal brace from bottom-centre up toward the corner post
                dz = H - TOP_H / 2 - RING_H / 2;
                brace(L / 2, RING_H / 2, max(T / 2, L / 2 - dz), RING_H / 2 + min(dz, L / 2 - T / 2));
            }
        }
    }
}

module mirror_s(m, L) {
    if (m == 0) children();
    else translate([L, 0]) mirror([1, 0]) children();
}

// Straight bar of width BRACE_W between two points.
module brace(x0, z0, x1, z1) {
    d = [x1 - x0, z1 - z0];
    n = [-d[1], d[0]] / norm(d) * BRACE_W / 2;
    polygon([[x0, z0] + n, [x1, z1] + n, [x1, z1] - n, [x0, z0] - n]);
}

// One side, extruded FRAME_T deep, placed with its outer face at y = 0 (front).
module support_side(L, H) {
    translate([0, FRAME_T, 0]) rotate([90, 0, 0])
        linear_extrude(FRAME_T) support_side_profile(L, H);
}

// Slot rows for a support of height H.
function support_rows(H) = H > SLOT_ROW_LOW + 2 * GRID
    ? [SLOT_ROW_LOW, H - SLOT_ROW_TOP_DROP]
    : [SLOT_ROW_LOW];                                 // low support: one row (decision 36)

// Support of length L (along x), height H and depth D (along y; MODULE unless square).
module support(L, H, D = MODULE) {
    rows = support_rows(H);
    difference() {
        union() {
            support_side(L, H);                                               // front, y = 0
            translate([L, D, 0]) rotate([0, 0, 180]) support_side(L, H);      // back
            translate([0, D, 0]) rotate([0, 0, -90]) support_side(D, H);      // left, x = 0
            translate([L, 0, 0]) rotate([0, 0, 90]) support_side(D, H);       // right, x = L
        }
        for (z = rows) {
            for (s = slot_positions(L)) {
                slot_at([s, 0, z], [1, 0, 0], [0, 1, 0], [0, 0, 1]);          // front
                slot_at([s, D, z], [1, 0, 0], [0, -1, 0], [0, 0, 1]);         // back
            }
            for (s = slot_positions(D)) {
                slot_at([0, s, z], [0, 1, 0], [1, 0, 0], [0, 0, 1]);          // left
                slot_at([L, s, z], [0, 1, 0], [-1, 0, 0], [0, 0, 1]);         // right
            }
        }
        // bottom sockets: stand on a riser's pegs (decision 52)
        for (x = [PEG_INSET, L - PEG_INSET], y = [PEG_INSET, D - PEG_INSET])
            peg_socket([x, y, 0]);
    }
    for (x = [PEG_INSET, L - PEG_INSET], y = [PEG_INSET, D - PEG_INSET])
        peg([x, y, H]);
}

module support_tall_full() support(MODULE, SUPPORT_H_TALL);
// Half length (3" along x, decision 92): on the short sides the two top corner pieces
// meet in a continuous top bar and the braces end where the gussets start.
module support_tall_half() support(HALF, SUPPORT_H_TALL);
// Low (1", decision 94): ring frame with no braces or gussets; one slot row (decision 36).
module support_low_full() support(MODULE, SUPPORT_H_LOW);
// Low half (3" x 6" x 1", decision 96): the low ring frame at half length; on the 3"
// front and back the top corner pieces meet in one bar on the ring, so those faces are solid.
module support_low_half() support(HALF, SUPPORT_H_LOW);
// Tall 3x3 (3" x 3" x 3", decision 97): every side is like the half's 3" side, a
// continuous top bar over two braces; a shared square base for 3x3 parts (#39, #41).
module support_tall_3x3() support(HALF, SUPPORT_H_TALL, HALF);
// Low 3x3 (3" x 3" x 1", decision 98): the low ring frame at 3" on every side; each side
// is like the low half's 3" face, a top bar on the ring, so all four walls are solid.
module support_low_3x3() support(HALF, SUPPORT_H_LOW, HALF);
