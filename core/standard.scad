// Hive Ramparts — dimensional standard (design v2, decisions 16–40).
// Every system dimension lives here; parts never hard-code these numbers.
// Constants are UPPER_CASE so tests/conftest.py can parse them.
// Functions here are mirrored in tests/conftest.py.

// --- Grid, module and heights ------------------------------------------------
GRID           = 25.4;          // 1 inch (decision 6)
MODULE         = 6 * GRID;      // 152.4, full module (decision 27)
HALF           = 3 * GRID;      // 76.2, half module (decision 27)
SUPPORT_H_TALL = 3 * GRID;      // 76.2 (decision 24)
SUPPORT_H_LOW  = 1 * GRID;      // 25.4 (decision 24)
TILE_T         = 14;            // walkway tile thickness (decision 28)
FACADE_BODY    = 15;            // minimum facade body depth (decision 32)
FRAME_T        = 12.7;          // support frame member thickness, tunable (decision 35)

function WALK_H(h)   = h + TILE_T;              // walkway surface height
function FACADE_H(h) = WALK_H(h);   // facade top: flush with the walkway, no lip (decision 90)

// --- Clip slots: push-fit tapered pocket, measured from the reference --------
// Profile across the mouth (width) vs depth into the part. See
// reference-plinth-system.md; values re-measured on PlinthSupport.stl.
SLOT_MOUTH_W   = 14.0;          // width at the face
SLOT_MOUTH_D   = 2.0;           // straight lead-in depth
SLOT_TAPER_W   = 13.5;          // width where the taper starts (after a 0.25 step)
SLOT_NECK_W    = 10.5;          // width after the taper and behind the detent
SLOT_NECK_D    = 4.1;           // depth where the taper reaches SLOT_NECK_W
SLOT_DETENT_W  = 10.0;          // narrowest width (barb the clip snaps past)
SLOT_DETENT_D0 = 5.0;           // depth where the detent reaches SLOT_DETENT_W
SLOT_DETENT_D1 = 5.9;           // depth where the slot steps back out to SLOT_NECK_W
SLOT_D         = 10.43;         // total depth
SLOT_H         = 4.2;           // slot height (clip thickness + play)
SLOT_PITCH     = 3 * GRID;      // 76.2 between slots along a face (decision 34)
SLOT_FIRST     = 1.5 * GRID;    // 38.1 from a piece's end to its first slot (decision 34)
SLOT_ROW_LOW   = 5.0;           // bottom slot row centre above the table (reference 5.03)
SLOT_ROW_TOP_DROP = 4.6;        // top slot row centre below the support top (reference 4.62)
SLOT_ROW_TILE  = TILE_T / 2;    // tile edge slots at mid-thickness

// --- Pegs and holes (walkway tile on support, decision 19) --------------------
PEG_D          = 5.0;           // reference base ~5.1
PEG_H          = 4.0;           // reference 76.4 -> 80.4
PEG_INSET      = 6.6;           // peg centre from both outer faces (reference ~6.6)
FIT_CLEARANCE  = 0.2;           // the one fit knob for every mating surface
HOLE_D         = PEG_D + 2 * FIT_CLEARANCE;
HOLE_DEPTH     = PEG_H + 0.6;

// --- Snap pin and its hole (decisions 134-137, sizes measured on Pin.stl) --------
PIN_D          = 3.77;          // body diameter
PIN_L          = 7.39;          // overall length; half goes into each part
PIN_H          = 3.19;          // height lying on its flat; the flat also keys it in the hole
PIN_CHAMFER    = 0.6;           // 45° chamfer at each end
PIN_SPLIT_W    = 0.98;          // split between the prongs
PIN_SPLIT_D    = 2.9;           // depth of the split from each end
PIN_DIMPLE_END = 2.1;           // dimple centre from the pin's end
PIN_DIMPLE     = 0.4;           // dimple depth: about the biggest bump less FIT_CLEARANCE, plus 0.1
PIN_TIP_R      = 0.2;           // blunt tip of the 45° dimples and bumps
PIN_BUMP       = 0.5;           // bump height: the only one that held in print (decision 146)
PIN_HOLE_D     = PIN_D + 2 * FIT_CLEARANCE;
PIN_HOLE_DEPTH = PIN_L / 2 + FIT_CLEARANCE;
PIN_LEAD       = 0.4;           // 45° lead-in at the hole's mouth

// --- Riser (stacking supports, decisions 52-55) --------------------------------
RISER_H        = 14.25;         // TILE_T + 0.25 wiggle room (decision 53)

// --- Support frame -----------------------------------------------------------
RING_H         = FRAME_T;       // bottom ring height
TOP_H          = FRAME_T;       // top corner piece height
TOP_LEN        = 2 * GRID;      // top corner piece length along each side (clears top slots)
BRACE_W        = 10;            // diagonal brace width (perpendicular)

// --- Facade ------------------------------------------------------------------
END_SLOT_INSET = 0.75 * GRID;   // end-slot centre from the facade's bottom and top (tall)
END_SLOT_INSET_LOW = 10;        // low facade end-slot inset: 3 below, 5.4 between, 3 above (decision 100)

// End-slot centre heights above the facade's bottom, two per end (decisions 63, 100).
function END_SLOT_INSET_FOR(h) = h > SUPPORT_H_LOW ? END_SLOT_INSET : END_SLOT_INSET_LOW;
function END_SLOT_Z(h) = [END_SLOT_INSET_FOR(h), FACADE_H(h) - END_SLOT_INSET_FOR(h)];

// --- Walkway paving: octagon-and-dot, 4.8.8 (decisions 46-50) --------------------
OCT_PITCH      = 0.5 * GRID;    // 12.7: 12 x 12 octagons per full tile, 6 x 12 per half
OCT_GROOVE_W   = 2.0;           // groove width at the stone tops (>= 2 * depth: 45° flanks or flatter)
OCT_GROOVE_D   = 1.0;           // groove depth below the octagon tops
OCT_DOT_DROP   = 0.6;           // dots sit this far below the octagon tops (jade accent)

// --- Print rules (decision 4) -------------------------------------------------
MIN_FEATURE    = 1.6;           // 4 perimeters at 0.4 mm
MAX_OVERHANG   = 45;            // degrees from vertical
EPS            = 0.01;          // CSG overlap, never visible

// --- Fluted facade (decisions 104-106) ----------------------------------------------
FLUTE_PITCH    = 0.75 * GRID;   // 19.05: 8 flutes per full facade, 4 per half (kit sheet)
FLUTE_RIB_W    = 2 * MIN_FEATURE; // rib front; each facade end carries half a rib
FLUTE_RIB_D    = 4.5;           // rib depth in front of the body just under the cap; deepest flute
FLUTE_STEP     = 1.5;           // cap and base stand this far in front of the ribs, 45° edges
FLUTE_BAND_H   = 5;             // cap and base band height, without the 45° edge
FLUTE_FOOT     = 13;            // facade thickness at the ribs, tapered down to the table (decision 106)
FLUTE_RELIEF   = FLUTE_RIB_D + FLUTE_STEP; // cap depth in front of the body (decision 32)

// Local overrides (git-ignored). Later assignments win, so this must stay last.
include <../local.scad>
