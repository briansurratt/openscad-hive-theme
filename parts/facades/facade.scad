// Facade (design v2 §5.4): themed skin that clips onto the front of a support.
// Use frame = print frame (printed upright, decision 37): x in [0, L], front face
// y = 0, flat back y = FACADE_BODY (against the support), z from the table up to
// FACADE_H(h). Sub-patterns add relief in front of the body, at y < 0 (decision 32);
// catalogue.scad shifts those parts back onto the origin for printing.

include <../../core/standard.scad>
use <../../core/grid.scad>
use <../../core/slot.scad>
use <../supports/support.scad>
use <../../hive/flute.scad>
use <../../hive/spiked_relief.scad>

// Slot negatives shared by every pattern: back slots (matching the support's front slots)
// and on-edge end slots.
module facade_slots(L, h) {
    B = FACADE_BODY;
    for (z = support_rows(h), s = slot_positions(L))
        slot_at([s, B, z], [1, 0, 0], [0, -1, 0], [0, 0, 1]);
    for (z = END_SLOT_Z(h)) {
        slot_at([0, B / 2, z], [0, 0, 1], [1, 0, 0], [0, 1, 0], "edge");
        slot_at([L, B / 2, z], [0, 0, 1], [-1, 0, 0], [0, 1, 0], "edge");
    }
}

module plain_solid(L, h) cube([L, FACADE_BODY, FACADE_H(h)]);

// Fluted (decisions 104-106; tall facades only): pointed flutes between ribs, under a cap
// band and over a base band. Below the cap the front tapers down to FLUTE_FOOT.
// Ribs sit on the multiples of FLUTE_PITCH, so each end carries half a rib and any 3" step
// continues the pattern.

// Height of a band with its 45° edge: the flutes run between these.
FLUTE_SILL = FLUTE_BAND_H + FLUTE_STEP;

// Rib front, measured from the back: the taper's slope and its thickness at height z.
function flute_lean(H) = (FACADE_BODY + FLUTE_RIB_D - FLUTE_FOOT) / (H - FLUTE_SILL);
function rib_t(H, z) = FLUTE_FOOT + flute_lean(H) * z;

module fluted_solid(L, h) {
    H = FACADE_H(h);
    p = FLUTE_PITCH;
    t = rib_t(H, FLUTE_SILL);
    difference() {
        fluted_wall(L, H);
        // At the sill a flute only goes as deep as the lower back slots allow.
        for (i = [0 : round(L / p) - 1])
            translate([(i + 0.5) * p, FACADE_BODY - t, FLUTE_SILL])
                flute(p - FLUTE_RIB_W, FLUTE_RIB_D, H - 2 * FLUTE_SILL - MIN_FEATURE,
                      d_sill = t - SLOT_D - MIN_FEATURE, lean = flute_lean(H));
    }
}

// The wall before fluting: cap, tapered front and base band, each band with a 45° edge.
module fluted_wall(L, H) {
    function front(t) = FACADE_BODY - t;
    cap = front(FACADE_BODY + FLUTE_RELIEF);
    rotate([90, 0, 90]) linear_extrude(L) polygon([
        [FACADE_BODY, 0], [FACADE_BODY, H],
        [cap, H], [cap, H - FLUTE_BAND_H],
        [front(rib_t(H, H - FLUTE_SILL)), H - FLUTE_SILL],
        [front(rib_t(H, FLUTE_SILL)), FLUTE_SILL],
        [front(rib_t(H, FLUTE_BAND_H) + FLUTE_STEP), FLUTE_BAND_H],
        [front(rib_t(H, 0) + FLUTE_STEP), 0]]);
}

// Spiked (decisions 118-126; low facades only): ribs of large tapered spikes meeting at
// mid-height, a small spike halfway between, all standing proud of a flare at the top and foot.
module spiked_solid(L, h, blunt_top, blunt_foot) {
    H = FACADE_H(h);
    function edge(scale, lean, blunt) = spiked_edge(
        SPIKED_FLARE * scale, lean,
        [SPIKED_PROUD * scale, SPIKED_PROUD * scale / 2],
        [H / 2, H * 2 / 9],                         // decisions 123, 126
        SPIKED_SPUR, blunt ? SPIKED_BLUNT_H : 0);
    spiked_wall(L, H, FACADE_BODY, SPIKED_PITCH, SPIKED_W,
                top = edge(1, SPIKED_LEAN_TOP, blunt_top),
                foot = edge(SPIKED_FOOT, SPIKED_LEAN_FOOT, blunt_foot));
}

module facade(L, h, pattern = "plain", blunt_top = SPIKED_BLUNT_TOP, blunt_foot = SPIKED_BLUNT_FOOT) {
    difference() {
        if (pattern == "plain") plain_solid(L, h);
        else if (pattern == "fluted") fluted_solid(L, h);
        else if (pattern == "spiked") spiked_solid(L, h, blunt_top, blunt_foot);
        else assert(false, str("unknown facade pattern: ", pattern));
        facade_slots(L, h);
    }
}

module facade_tall_full_plain() facade(MODULE, SUPPORT_H_TALL, "plain");
module facade_tall_half_plain() facade(HALF, SUPPORT_H_TALL, "plain");
module facade_low_full_plain()  facade(MODULE, SUPPORT_H_LOW, "plain");
module facade_low_half_plain()  facade(HALF, SUPPORT_H_LOW, "plain");

module facade_tall_full_fluted() facade(MODULE, SUPPORT_H_TALL, "fluted");
module facade_tall_half_fluted() facade(HALF, SUPPORT_H_TALL, "fluted");

module facade_low_full_spiked(blunt_top = SPIKED_BLUNT_TOP, blunt_foot = SPIKED_BLUNT_FOOT)
    facade(MODULE, SUPPORT_H_LOW, "spiked", blunt_top, blunt_foot);
module facade_low_half_spiked(blunt_top = SPIKED_BLUNT_TOP, blunt_foot = SPIKED_BLUNT_FOOT)
    facade(HALF, SUPPORT_H_LOW, "spiked", blunt_top, blunt_foot);
