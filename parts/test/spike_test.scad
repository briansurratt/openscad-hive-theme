// Spike test plate: one bay of the ridged texture pattern (#18) at low facade height, on a
// thin wall, printed upright like a facade. Two bay spikes with three fine ribs between
// them, the same at the top and the foot. The points and the 1mm ribs are thinner than
// MIN_FEATURE (decisions 117, 126), so this shows how they really print.

include <../../core/standard.scad>
use <../../hive/spike.scad>

BAY    = 0.75 * GRID;               // decision 111
WALL   = 6;                         // wall thickness behind the spikes
MARGIN = 3;                         // wall beside the outer spikes
TALL   = FACADE_H(SUPPORT_H_LOW);
BIG    = [2, 3, TALL / 3];          // bay spike: width, out, length (decisions 111, 116)
FINE   = [1, 1.5, TALL * 2 / 9];    // fine rib: half size, 2/3 as long (decisions 114, 117)

module spike_test() translate([0, BIG[1], 0]) {
    cube([BAY + 2 * MARGIN, WALL, TALL]);
    for (i = [0 : 4]) translate([MARGIN + i * BAY / 4, 0, 0]) {
        s = i % 4 == 0 ? BIG : FINE;
        spike(s[0], s[1], s[2]);
        translate([0, 0, TALL]) mirror([0, 0, 1]) spike(s[0], s[1], s[2]);
    }
}
