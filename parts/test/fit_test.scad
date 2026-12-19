// Fit test plate (< 30 min): a 1-cell floor sample with ports on two opposite
// edges, and a 1-cell wall stub with one outer-face port. Print two plates,
// join them with official OpenLOCK 5.4 clips, and tune FIT_CLEARANCE in
// local.scad until the clips hold firmly without forcing.

include <../../core/standard.scad>
use <../floors/floor.scad>
use <../walls/wall_straight.scad>

module fit_test() {
    floor_tile(1, 1, ["S", "N"]);
    stub_at = [0, GRID + FIT_TEST_GAP, 0];
    translate(stub_at)
        let($origin = stub_at) wall_straight(1, FIT_TEST_WALL_H);
}
