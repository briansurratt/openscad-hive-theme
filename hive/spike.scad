// Spike: a tapered raised point, standing on an edge of a wall and fading into it.
// Large ones are spikes, half-size ones are fine ribs (decisions 116, 117).
// Grid-agnostic and support-free printed upright, either way up.
//
// Local frame, as in flute.scad: x across the spike (centred on 0), y into the wall (0 at
// the wall's front, so the spike stands out to y = -d), z along the spike from its wide end.
// The section at z = 0 is an isosceles triangle, base w on the wall and d out. Width and
// depth shrink evenly to a point, flush with the wall, at z = h.
//
// For a spike hanging from a top edge: translate([x, 0, H]) mirror([0, 0, 1]) spike(...).
// Its underside then leans out by at most atan(d / h), so d <= h keeps it within 45°.

SPIKE_ROOT = 1;         // how far the spike reaches into the wall, so the union is clean

// w = width on the wall, d = how far it stands out, h = length from wide end to point.
module spike(w, d, h) {
    assert(d <= h, "spike stands out further than its length: hung from a top edge it would overhang past 45°");
    r = SPIKE_ROOT;
    polyhedron(
        points = [[-w / 2, r, 0], [-w / 2, 0, 0], [0, -d, 0], [w / 2, 0, 0], [w / 2, r, 0],
                  [0, 0, h], [0, r, h]],
        faces = [[0, 1, 2, 3, 4],               // wide end
                 [1, 5, 2], [2, 5, 3],          // the two faces that show
                 [0, 6, 5, 1], [3, 5, 6, 4],    // sides and back, inside the wall
                 [4, 6, 0]]);
}
