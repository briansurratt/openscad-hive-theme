// Spiked wall: large tapered spikes with a small one halfway between, standing proud of a
// flare along the top and the foot (decisions 118-126). Support-free printed upright.
//
// Local frame: x along the wall, y into it (0 at the body's front, so the relief stands out
// to y < 0), z up. The front is one surface, described by how far it stands out at a
// distance d from the nearest edge:
//
//   flare   a circular arc, tangent to the wall where it starts, `out` at the edge
//   spike   added to the flare; `proud` at the edge, shrinking evenly to nothing at `len`
//   spur    near the edge a spike widens until it meets its neighbours, with hollow sides,
//           which makes the scallops
//
// A blunt edge holds the edge's section for `blunt` mm before the curves start.
// spike.scad has the plain spike, on a flat wall and without spurs.

SPIKED_ARC_N   = 8;                         // facets along a flare
SPIKED_ROW_H   = 1.5;                       // facet height between flare and spur end
SPIKED_ACROSS  = [0, 0.2, 0.45, 0.7, 1];    // facet corners from a spike's crest to its side
SPIKED_SLIVER  = 0.15;                      // narrowest facet beside a spike

// One edge: [flare out, flare lean at the edge in degrees, large and small spike proud of
// the flare, large and small spike length, spur length, blunt face height].
function spiked_edge(out, lean, proud, len, spur, blunt) = [out, lean, proud, len, spur, blunt];

function _clamp01(v) = max(0, min(1, v));
function _arc_r(e) = e[0] / (1 - cos(e[1]));

// Remaining share of a length, 1 at the edge (or the blunt face) and 0 at the end.
function _left(d, len, blunt) = _clamp01(1 - (d - blunt) / (len - blunt));

function _flare(e, d) =
    let(r = _arc_r(e), u = max(0, r * sin(e[1]) - max(0, d - e[5])))
    r - sqrt(max(0, r * r - u * u));

// Half width of spike k (0 large, 1 small): w/2, narrowing over its last three quarters,
// plus the spur, which fills the cell (half width c) at the edge.
function _half_w(e, k, d, w, c) =
    let(p = _left(d, e[3][k], e[5]), q = _left(d, e[4], e[5]))
    w / 2 * min(1, 1.3 * p) + (c - w / 2) * pow(q, 1.6);

// Relief at x from the crest of spike k.
function _relief(e, k, d, x, w, c) =
    let(p = _left(d, e[3][k], e[5]), q = _left(d, e[4], e[5]), hw = _half_w(e, k, d, w, c),
        t = hw > 0 ? min(1, abs(x) / hw) : 1)
    _flare(e, d) + e[2][k] * p * pow(1 - t, 1 + q);

// Distances from the edge where the surface has a row of corners, out to mid-height.
function _rows(e, mid) =
    let(r = _arc_r(e), end = e[5] + r * sin(e[1]), n = max(1, ceil((e[4] - end) / SPIKED_ROW_H)))
    concat(e[5] > 0 ? [0] : [],
           [for (i = [0 : SPIKED_ARC_N]) end - r * sin(e[1] * (1 - i / SPIKED_ARC_N))],
           [for (i = [1 : n]) end + (e[4] - end) * i / n],
           [mid]);

// The spiked wall, L long, H high, with a flat back at y = body. pitch = distance between
// large spikes; the first is pitch/4 in, so a wall of whole pitches cuts none of them.
// w = spike width clear of the spurs.
module spiked_wall(L, H, body, pitch, w, top, foot) {
    c = pitch / 4;                                      // a cell is one spike, 2c wide
    cells = round(L / (2 * c));
    assert(abs(cells * 2 * c - L) < 0.001 && cells % 2 == 0, "spiked wall: length is not a whole number of pitches");
    a = SPIKED_ACROSS;
    m = len(a) - 1;
    fr = _rows(foot, H / 2);
    tr = _rows(top, H / 2);
    // rows from the foot up: [edge, distance from it, height]
    rows = concat([for (d = fr) [foot, d, d]],
                  [for (i = [len(tr) - 2 : -1 : 0]) [top, tr[i], H - tr[i]]]);
    // columns: each cell's left side, then its spike's corners; the last cell adds the end
    cols = concat([for (i = [0 : cells - 1]) each concat([[i, -c, 0]],
                       [for (j = [-m : m]) [i, 0, sign(j) * a[abs(j)]]])],
                  [[cells - 1, c, 0]]);
    nx = len(cols);
    nz = len(rows);
    function grid_w(r, k) = max(0.1, min(c - SPIKED_SLIVER, _half_w(r[0], k, r[1], w, c)));
    function pt(col, r) =
        let(k = col[0] % 2, x = col[1] + col[2] * grid_w(r, k))
        [(2 * col[0] + 1) * c + x, -_relief(r[0], k, r[1], x, w, c), r[2]];
    function id(i, j) = i * nz + j;
    b = nx * nz;                                        // back corners: b..b+3
    polyhedron(
        points = concat([for (col = cols) for (r = rows) pt(col, r)],
                        [[0, body, 0], [L, body, 0], [L, body, H], [0, body, H]]),
        faces = concat(
            // front, each quad split so that the facets mirror about the crest and mid-height
            [for (i = [0 : nx - 2]) for (j = [0 : nz - 2])
                let(p = id(i, j), q = id(i, j + 1), r = id(i + 1, j + 1), s = id(i + 1, j),
                    left = i % (2 * m + 2) <= m, low = j < len(fr) - 1)
                each (left == low ? [[p, q, r], [p, r, s]] : [[p, q, s], [q, r, s]])],
            [concat([for (i = [0 : nx - 1]) id(i, 0)], [b + 1, b]),                   // foot
             concat([for (i = [nx - 1 : -1 : 0]) id(i, nz - 1)], [b + 3, b + 2]),     // top
             concat([for (j = [nz - 1 : -1 : 0]) id(0, j)], [b, b + 3]),              // left end
             concat([for (j = [0 : nz - 1]) id(nx - 1, j)], [b + 2, b + 1]),          // right end
             [b + 3, b, b + 1, b + 2]]),                                              // back
        convexity = 6);
}
