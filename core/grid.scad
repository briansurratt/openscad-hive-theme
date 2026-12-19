// Grid helpers.
include <standard.scad>

function cells(n) = n * GRID;

// Slot centres along a face of length len: 1.5" from the end, then every 3" (decision 34).
function slot_positions(len) = [for (s = [SLOT_FIRST : SLOT_PITCH : len - SLOT_FIRST + EPS]) s];
