// Hive Ramparts — dimensional standard.
// Every system dimension lives here; parts never hard-code these numbers.
// See docs/design.md §3 and decision-log.md.
// Constants are UPPER_CASE so tests/conftest.py can parse them.

// --- Grid and heights (decisions 3, 6, 7, 8) ---------------------------------
GRID          = 25.4;          // 1 inch, OpenLOCK spec (decision 6)
BASE_H        = 6.0;           // OpenForge base height (≤ 6.5)
WALL_T        = 18;            // wall thickness, inside the tile edge (decision 7)
WALL_H_TALL   = 3 * GRID;      // 76.2, above the floor surface (decision 8)
WALL_H_SHORT  = 1 * GRID;      // 25.4 (decision 8)

// --- Floor tile (decision 11: single colour, painted border) ----------------
FLOOR_TOP_T   = 2.0;           // stone top above the base
FLOOR_H       = BASE_H + FLOOR_TOP_T;   // 8.0, floor surface height
BORDER_W      = 2.0;           // raised border band width
BORDER_H      = 0.8;           // raised border band height (4 layers at 0.2)

// --- Print rules (decision 4, design §6) ------------------------------------
MIN_FEATURE   = 1.6;           // 4 perimeters at 0.4 mm
MAX_OVERHANG  = 45;            // degrees from vertical
FIT_CLEARANCE = 0.2;           // the one fit knob for every mating surface
FIT_CLEARANCE_BASELINE = 0.2;  // clearance already built into OpenLOCK slot dims
EPS           = 0.01;          // CSG overlap, never visible

// --- Fit test plate ------------------------------------------------------------
FIT_TEST_GAP    = 5;           // gap between floor sample and wall stub
FIT_TEST_WALL_H = 12;          // wall stub height

// Local overrides (git-ignored). Later assignments win, so this must stay last.
include <../local.scad>
