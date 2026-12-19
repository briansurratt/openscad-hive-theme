// Grid placement helpers. Parts position themselves with these, never with raw
// translate() of system dimensions.

include <standard.scad>

function cells(n) = n * GRID;

// Move children to the corner of cell (x, y).
module on_cell(x, y, z = 0) translate([cells(x), cells(y), z]) children();

// Place children on a cell edge, rotated so local +Y points into the cell.
// side: "S" (y = 0 edge), "N", "W", "E".
module on_edge(x, y, side = "S") {
    if (side == "S") on_cell(x, y) children();
    if (side == "N") on_cell(x + 1, y + 1) rotate([0, 0, 180]) children();
    if (side == "W") on_cell(x, y + 1) rotate([0, 0, 270]) children();
    if (side == "E") on_cell(x + 1, y) rotate([0, 0, 90]) children();
}

// Move children to a grid corner (intersection of grid lines).
module on_corner(x, y, z = 0) on_cell(x, y, z) children();
