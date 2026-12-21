# Decision Log — Hive Rampart Modular Terrain (OpenSCAD)

Goal: a parametric OpenSCAD component system, printable on FDM in PLA, for recreating the jade Hive rampart kit from *Destiny 2: The Witch Queen* (walls, arches, curved walls, buttresses, cornices, trim, floor tiles).

## Givens
- 2026-12-18 — Printer: FDM, PLA (known from earlier work).
- 2026-12-18 — Tooling: OpenSCAD; STLs rendered in the workspace and sent as files.

## Questions and decisions
| # | Date | Question | Answer / decision |
|---|------|----------|-------------------|
| 1 | 2026-12-18 | What scale and use is the terrain for? | 28–32mm tabletop wargaming |
| 2 | 2026-12-18 | How should pieces join each other? | OpenLOCK clips |
| 3 | 2026-12-18 | Should walls and floors match OpenForge's grid and bases? | Match OpenForge: 1" grid, standard bases, walls on tile edges, curves in whole grid squares |
| 4 | 2026-12-18 | How detailed should the spiky Hive trim be? | Support-free stylized: overhangs ≥45°, print in wall orientation, sturdy for table use |
| 5 | 2026-12-18 | What goes in the first release? | Design doc first: architecture and module plan in Markdown/Mermaid before any code |

| 6 | 2026-12-18 | Q1: Grid pitch 25.4mm or 25mm? | 25.4mm (OpenLOCK inch spec) |
| 7 | 2026-12-18 | Q2: Wall placement and thickness? | Fully inside the tile edge (OpenForge edge-wall style); thicker rampart look; `WALL_T` = 18mm |
| 8 | 2026-12-18 | Q3: Wall heights? | Tall = 3" (76.2mm), short = 1" (25.4mm), excluding base |
| 9 | 2026-12-18 | Q4: Source of OpenLOCK slot geometry? | Redraw natively in OpenSCAD from published/measured dimensions (target clip v5.4); verified by a physical fit test. No vendored template. |
| 10 | 2026-12-18 | Q5: Stained-glass windows? | Relief only: pointed window carved into the wall face, painted |
| 11 | 2026-12-18 | Q6: Two-colour floor tiles? | Paint: single-colour print, raised border band painted jade |
| 12 | 2026-12-18 | Q7: Narrow corridors with 18mm walls? | Keep 18mm walls everywhere; corridors walled on both sides are at least 3 squares wide (76.2 − 36 = 40.2mm clear). Floor tile sizes must include 3-wide pieces. |
| 13 | 2026-12-18 | Q8: Source of OpenLOCK slot measurements? | Published dimensions researched online (Claude), confirmed by the physical fit test in R1 |
| 14 | 2026-12-18 | Must the system interchange with real OpenLOCK / OpenForge pieces? | **No.** OpenLOCK and OpenForge are the foundation patterns (grid, base, clip-and-slot), not a compatibility target. Refines decisions 2, 3, 9 and 13: the slot and clip are the system's own, may diverge from OpenLOCK, and the system supplies its own printable clip. |
| 15 | 2026-12-18 | How do wall ends join each other? (R1-5 follow-up) | Option 3: rotated slot. Wall ends get the slot turned 90° so the chamber runs vertically within the 18mm thickness; joined wall-to-wall with the system clip. |

| 16 | 2026-12-18 | Intent check | **Revised intent:** the kit is exterior architecture. First objective is a playable surface on the *exterior* of the Hive ramparts, not an interior dungeon. Earlier answers may rest on dungeon-style assumptions, and OpenLOCK/OpenForge were referenced without full knowledge of them. **Decisions 2, 3, 7, 9, 12, 13, 14, 15 and R1-1…R1-11 are under review.** Still standing unless revisited: 1 (28–32mm), 4 (support-free stylized), 5 (design first), 10 (relief windows), 11 (paint). Decisions 6 (grid) and 8 (wall heights) to be re-confirmed. R1 code is paused. |
| 17 | 2026-12-18 | Where do minis stand and fight? | Both levels: ground level outside the walls, and walkable rampart tops, linked by stairs or ramps. |
| 18 | 2026-12-18 | What do the walls stand on at ground level? | Depends on the environment: walls must stand freestanding directly on the table, **and** work with optional printed ground tiles. Neither may be required by the other. |
| 19 | 2026-12-18 | How does the walkway attach to the walls? | Walkways are separate pieces that sit on top of the ramparts: pegs on the rampart tops, matching holes in the walkway's underside. |
| 20 | 2026-12-18 | Do wall sections join each other at their ends? | Yes, with the system's own printed clips, to keep options open for how pieces connect. Constraint: an end slot must open at the bottom of the wall so the clip can be dropped in; it then rests on the table or ground tile. Clip orientation depends on wall thickness (Q21). |
| 21 | 2026-12-19 | Wall thickness? | _Superseded:_ Brian supplied a reference system (support / walkway tile / facade; see `reference-plinth-system.md`). The themed part to build is the **facade** (equivalent of PlinthStraight1), which clips onto an unthemed structural support that carries a walkway tile. |
| 22 | 2026-12-19 | Reference analysis | Recorded facts, not decisions: 150mm module, support frame 76.4 tall with corner pegs, walkway tile 14 thick (surface ~90.4), facade 150 × 21.65 × 184. Push-fit tapered clip slots (14 → 10mm, 4.2 tall, 10.4 deep, no undercut), so decision 20's "open at the bottom" constraint does not apply. Facade end joins use rotated slots (consistent with decision 15). |
| 23 | 2026-12-19 | Interoperate with the reference system, or use it as a pattern? | **Pattern only.** The supplied files are a reference for structure (support + walkway tile + clip-on facade); the system has its own dimensions. |
| 24 | 2026-12-19 | Platform heights | Two: **support height 3" (76.2mm)** and **1" (25.4mm)**. The walkway tile sits on top of the support, so walkway surface = support height + tile thickness. |
| 25 | 2026-12-19 | Do the two heights share supports or facades? | No. Two separate sets of supports and facade (wall) elements, one per height, no overlap between them. |
| 26 | 2026-12-19 | Walkway tiles per height? | One set of walkway tiles, used on both platform heights. |
| 27 | 2026-12-19 | Module footprint | **6" (152.4mm)** main module (6 × 6 one-inch squares), plus **3" (76.2mm) half-length** supports, facades and tiles for odd lengths. |
| 28 | 2026-12-19 | Walkway tile thickness | **14mm** (as reference). Walking surfaces: 76.2 + 14 = **90.2mm** (tall), 25.4 + 14 = **39.4mm** (low). |
| 29 | 2026-12-19 | Clip and slot shape | **Reference push-fit**: tapered pocket 14 → 10mm wide, 4.2mm tall, ~10.4mm deep, no undercut; system prints its own clip. Used for every join, including rotated (on-edge) slots at facade ends. Supersedes the R1 OpenLOCK-chamber slot (R1-1, R1-3, decisions 9, 13). |
| 30 | 2026-12-19 | Part above the walkway | **Built into the facade**, like the reference: each facade includes its own parapet above walkway level. |
| 31 | 2026-12-19 | Parapet height | Hive walls barely rise above the platform: for now the facade top is **2mm above the walkway surface** (support + 14mm tile + 2mm). Facade heights: 76.2 + 14 + 2 = **92.2mm** (tall), 25.4 + 14 + 2 = **41.4mm** (low). |
| 32 | 2026-12-19 | Facade depth | Facades come in **sub-patterns, each with its own thickness**. Minimum flat body **15mm** (holds the 10.4mm back slots); each sub-pattern adds relief on top as needed. |
| 33 | 2026-12-19 | First step after the reset | **Update the design doc first** (design v2: support + walkway tile + clip-on facade). v1 kept as `hive-rampart-system-design-v1-superseded.md`. The R1 code is superseded except for the test harness, catalogue pattern and CI. Open questions P1–P7 are listed in design v2 §10. |
| 34 | 2026-12-19 | P1: Slot positions along a piece | **3" pitch, first slot 1.5" from each end**: full 6" pieces get 2 slots per side, half 3" pieces get 1, and slots line up across mixed full/half runs. |
| 35 | 2026-12-19 | P2: Support frame member thickness | Parameter `FRAME_T`, default **12.7mm** (1/2"), tunable after test prints. |
| 36 | 2026-12-19 | P3: Slot rows on the low (1") support | **One row, at the same height as the tall support's bottom row**, so low and tall pieces can clip side by side. Low facades carry the matching single back row. |
| 37 | 2026-12-19 | P4: Facade print orientation | **Standing upright** (like the reference), on its bottom edge. All relief is designed within the 45° overhang rule. |
| 38 | 2026-12-19 | P5: Walkway tile print orientation | **On edge** (like the reference). Paving texture and underside features must also satisfy the 45° rule in that orientation. |
| 39 | 2026-12-19 | P6: Spiked trim vs the 2mm lip | **Spikes may rise higher**: some sub-patterns add thorns above the lip (guide: up to 1" above the walkway), like the reference's spires. The plain lip stays 2mm. |
| 40 | 2026-12-19 | P7: Facade length vs supports | **Both allowed**: default is matched (full facade on full support, half on half), and the 3" slot pitch also allows staggered placement across support joints. Tests must check alignment at 3" offsets. |

| 41 | 2026-12-19 | Where do project resources live? | GitHub repo **briansurratt/openscad-hive-theme**. Move the project there once the v2 R1 agent finishes, bringing the full local history (old R1 + v2). |

| 42 | 2026-12-19 | Review of v2 R1 | Brian: "all looks good." V2R1-1…13 accepted as implemented. Physical fit test (`fit_test` + clips) to be printed and verified by Brian later; results may revise clip interference, slot roofs, or tile printing (brim). |
| 43 | 2026-12-19 | Keep tile edge slots, given pegged tiles can't slide onto clips? | **Keep them for now.** As in the reference, the same walkway tiles are also laid directly on the table as ground tiles (cf. decision 18), and there they join edge to edge with clips. On supports, tile-to-tile clips are optional: pegs and the clipped supports hold the tiles in line. Underside pockets stay omitted (V2R1). |
| 44 | 2026-12-19 | Physical check: support + tile | **Verified by print.** Brian printed `support_tall_full` and `tile_full`; they fit well together. `FIT_CLEARANCE` 0.2 confirmed for peg/hole. Still to verify by print: clip snap and strength, flat and on-edge slots (`fit_test`), facade. |
| 45 | 2026-12-19 | Does paving need to work as a movement grid? | **No.** Brian plays wargames that measure absolute distances, not square-based movement, so lining up with a grid is not a criterion for paving scale. Octagon paving exploration continues; a 0.5" (12.7mm) spacing preview has been rendered. |
| 46 | 2026-12-19 | Octagon paving spacing | **0.5" (12.7mm) pitch**: 12×12 octagons on a full tile, 6×12 on a half; octagons ~10.7mm across, dots ~3.3mm with 2mm grooves; seamless across tile joints. |
| 47 | 2026-12-19 | Octagon paving vs 4×4 slabs | **Replace the slabs.** Octagon paving (0.5") is the only walkway tile surface. |
| 48 | 2026-12-19 | Tile border with octagon paving | **Drop the 3mm raised border**: the pattern runs edge to edge and continues across joints. Supersedes the border part of decision 11 and V2R1 paving. |
| 49 | 2026-12-19 | Octagon paving dots | **Sunk 0.6mm** below the octagon tops (as prototyped, `OCT_DOT_DROP`). |
| 50 | 2026-12-19 | Octagon groove size | **Parameter**: groove width and depth adjustable, default **2mm wide × 1mm deep**, 45° sides. Width must stay ≥ `MIN_FEATURE` and keep dots ≥ `MIN_FEATURE`. Implied by decisions 46–48: dots on tile edges are split between neighbouring tiles. Still to verify by print: the exactly-45° groove sides when printed on edge. |
| 51 | 2026-12-19 | Octagon paving release | Merged `explore/octagon-paving` into `master` and adopted it: `tile_full` and `tile_half` use 0.5" octagon-and-dot paving edge to edge; slab paving, `PAVE_*` constants and exploration variants removed; groove width and depth are independent parameters (width ≥ 2 × depth enforced by an OpenSCAD assert and a test); new `tests/test_paving.py`; preview tool `tools/preview_tile.scad`. |
| 52 | 2026-12-19 | Stacking supports next to a tiled support | New part: a **riser** with the support's footprint, stacked on a support in place of a walkway tile, with the same peg-and-socket as the tile. The second-layer support sits on the riser. Supports also get **sockets in their bottom** so they can sit on a riser's pegs. |
| 53 | 2026-12-19 | Riser height | **Parameter `RISER_H`, default 14.25mm**: 0.25 above `TILE_T`, for a little wiggle room in vertical alignment. |
| 54 | 2026-12-19 | Riser shape | **Open frame ring**: `FRAME_T` (12.7) wide square ring, open in the middle, like the support's frame. Pegs on top and sockets underneath at the corner peg positions. |
| 55 | 2026-12-19 | Riser clip slots | **None.** Plain ring; alignment comes from the pegs and the clipped supports below. |
| 56 | 2026-12-19 | Peg fit (print result) | **Verified by Brian:** the peg and hole coupons in `fit_test` fit correctly at `FIT_CLEARANCE` 0.2. Confirms decision 44 at coupon level. |
| 59 | 2026-12-19 | Facades on stacked supports (a lower facade stands 1.75mm above the riser top, so an upper facade would collide) | **Deferred** to a follow-up: [issue #32](https://github.com/briansurratt/openscad-hive-theme/issues/32). Not considered in the riser release. |
| 57 | 2026-12-19 | Is the plan solid enough for issues and a release? What does "release" mean? | **Both** (Brian: "do both"). GitHub milestones, one per release in design v2 §9, mapped R*n* → v0.*n* (v0.1 = R1 … v0.7 = R7), with issues under each. Tag **v0.1** on `main` after PR 1 merged (merge commit `1772ab0`). Numbered 57 because 52–56 are taken on `feature/stacking-riser`. |
| 58 | 2026-12-19 | Where do open items go? | Pending print checks (clip snap, facade back slots, tile edge joins, octagon groove sides) are issues labelled `pending-print` under milestone v0.1, which stays open until they pass. The stacking riser (decisions 52–55) and support bottom sockets go under v0.2 alongside the other new support parts. New labels: `pending-print`, `new-part`. Issues #2–#30. |
| 60 | 2026-12-19 | How should issues be worked? | **Images are required** (Brian). An issue that produces a component attaches a render of it, plus close-ups of significant small details. An issue that changes a component or sub-component first attaches a render of it as it was before the work. Example: the octagon paving issue would have attached the 1.5" stone slab tile before starting and renders of the new tiles when done. Written into `CONTRIBUTING.md`, `CLAUDE.md` and a component issue template. |
| 61 | 2026-12-19 | Explore design elements before more code? | **Yes, corners and curves first** (Brian: printing is slower than coding; corners and curves could be tricky, so explore them before finalizing the v0.1 measurements). Design exploration only, in Markdown, Mermaid and plan sketches: `docs/explore-corners-curves.md`. Finding: 90° corners need no new supports, nothing in v0.1 has to change, and a plain facade end zone should be settled before v0.3. Questions Q1–Q8 in that doc, asked one at a time from decision 62. |
| 62 | 2026-12-19 | Q1: How do facades meet at an outside corner? | **Corner post for most corners** (Brian). Also explore the L-shaped facade for some corners. Brian's point: the post takes one clip from each facade, which is fine because that makes two; a 3" L leg gets only one support slot column. Worked out: same-height end slots would cross inside the post, so the post takes each facade's bottom slot on one face and top slot on the other. No hands; one post per height. The L is best with full 6" legs (O4b), which get both support slot columns. Finding: the low facade (41.4mm) needs an end-slot inset of about 10mm, because at 0.75" its two slots overlap. |
| 63 | 2026-12-19 | Q1b: End slots on the low (41.4mm) facades | **Two slots per end, inset about 10mm** from the bottom and top (3mm below, 7mm between, 3.4mm above), instead of the tall facade's 0.75". Low corner posts and low end joins keep two clips. Applies when the low facades are built (issue #10, v0.2). |
| 64 | 2026-12-19 | Q2: Should relief stop short of facade ends (plain end zone)? | **Decide per sub-pattern, with one hard rule** (Brian): a facade's joint edges are never thinner than the 15mm body, so no theming cuts into the body at an end. Whether raised relief may run to the end, and what that means for posts and inside corners, is worked out for each sub-pattern in v0.3. |
| 65 | 2026-12-19 | Q3: How do facades meet at an inside corner? | **Inside L-shaped facade** (Brian): simplest to use, one custom piece instead of two, and likely easiest to theme, though more expensive to print. Proposed legs: full 6" (I3b), so each leg gets both support slot columns and no half facades are needed; about 152 × 152mm in plan. One per sub-pattern and height. Inside corners need no new supports. |
| 66 | 2026-12-19 | Inside L leg length | **Make both**: full 6" legs (I3b) and 3" legs (I3) (Brian: 3" legs allow more layout options). A 3" leg lines up with one support slot column and is followed by a half facade. |
| 67 | 2026-12-19 | Outside L leg length | **Make both**: full 6" legs (O4b) and 3" legs (O4) (Brian). Corner set per sub-pattern and height: outside L 6" and 3", inside L 6" and 3"; plus one corner post per height for any sub-pattern. |
| 68 | 2026-12-19 | Q4: Which curve family first? | **Round corner first** (C1): quarter disc of 6" radius in one module, replacing a square outside corner, convex facade. It tests arc slots, curved paving and a curved facade without segmenting; the 2x2 sweep (C2) follows and reuses those rules. |
| 69 | 2026-12-19 | Q5: Printer bed size | **256 × 256mm or larger** (Brian). The round corner's parts print whole; the 2x2 sweep splits into 45° segments, two per quarter. |
| 70 | 2026-12-19 | Q6: Paving on curved tiles | **Straight grid, clipped** (Brian): the same world-aligned octagon grid as straight tiles, cut at the arc, so it continues seamlessly from neighbouring tiles. No arc border. Slivers thinner than `MIN_FEATURE` along the arc are to be checked when the tile is built. |
| 71 | 2026-12-19 | Q7: When to design concave (inside-curve) facades? | **Inside round corners are definitely needed** (Brian), but pinned for now; timing (fillet with the round corner, or with the sweep) to be settled later. The fillet (C3) needs an arc radius under 6" to avoid knife-edge tips. |
| 72 | 2026-12-19 | Q8: Clip slots on the round corner's arc | **One slot column at 45°** (Brian), the middle of the arc, instead of two at 22.5° and 67.5°. Tall: two clips (one per row); low: one. The curved facade is also held at both ends by end clips to the straight facades. |
| 73 | 2026-12-19 | When to build the 2x2 curve sweep (C2)? | **After launch** (Brian). New milestone **Post launch**; issue #36. v0.5 covers the round corner (C1). |
| 74 | 2026-12-19 | Two more curve concepts | Brian wants a **3" round corner** and a **180° arc spanning a 6" run end**, and asked whether the 180° piece is distinct or 2× the 90°. Explored (doc §4.1b): both built from 3" half pieces with r = 3" rounded corners; the **facade is shared** (a 90° r = 3" arc facade; the cap uses two), while the cap's support and tile are their own half piece (both corners rounded). Challenges: clip on a tight arc (0.32mm bow), corner peg moves onto the diagonal, curved frame section. |
| 75 | 2026-12-19 | Which release for the 3" round corner and 180° end cap? | **v0.5, before the 6" round corner** (Brian): smallest curved parts and the hardest arc for clips, so they find the risks first. Issues #37 (3" round corner) and #38 (end cap). |
| 76 | 2026-12-19 | Support for the 3" round corner | **A 3" × 3" quarter-disc support** (Brian), like the 6" round corner (C1) scaled to 3", replacing the half-with-rounded-corner idea from decision 74. The 6" corner module becomes quarter disc + a new 3" × 3" square support + a standard half. The 180° end cap is then exactly two quarter discs (supports, tiles and facades). |
| 77 | 2026-12-19 | Facade end slots on the 3" curve | **Straight 12.5mm ends before the curve** (Brian): the arc facade stays straight until there's room for the adjacent wall's end clip, rather than a custom clip. The 3" support becomes a 3" × 3" square with its outer corner rounded at r = 63.7mm (76.2 − 12.5), with 12.5mm flats under the facade tails. The 45° arc slot keeps the standard clip; a small flat patch at that slot is the fallback if the print coupon shows a poor seat. |
| 78 | 2026-12-19 | Straight ends on the 6" round corner too? | **No, only the 3" pieces** (Brian). Checked: a straight 10.43mm end slot in the 6" arc facade drifts 0.34mm outward over its depth, leaving 5.1mm of wall in front and 5.7mm behind (5.4 nominal). For comparison, the 3" arc without tails would leave 4.8mm, so the tails there are margin (for front relief), not a necessity. |
| 79 | 2026-12-19 | Validate the 3" curve by print | **Test print during #37** (Brian): a coupon of the 3" curve to check the end clip in the 12.5mm straight end (and whether the tails are needed) and the 45° arc clip seat. Added to #37 with the `pending-print` label. |
| 80 | 2026-12-19 | #39 bowls: bowl diameter | **2" (50.8mm)** (Brian). A small bowl, well inside the plinth top. |
| 81 | 2026-12-19 | #39: plinth height | **3" (76.2mm)** (Brian), the tall support height. |
| 82 | 2026-12-19 | #39: plinth shape | **Tapered pedestal** (Brian): 3" × 3" foot narrowing to about a 2" top under the bowl, like the white pedestals in the issue's reference. Taper kept within 45° so it prints without supports. |
| 83 | 2026-12-19 | #39: how the bowl locates on the plinth and the 3" × 3" tile | **The bowl's flat foot drops into a shallow round pocket** (Brian), sized with FIT_CLEARANCE. The bowl still stands flat on a bare table, and lifts off. |
| 84 | 2026-12-19 | #39: the special 3" × 3" floor tile | **A standard 14mm octagon-paved ground tile at 3" × 3"** (Brian), with clip slots on all four edges and the bowl pocket in the middle; also fits the 3" × 3" support (decision 76). |
| 85 | 2026-12-19 | #39: plinth base | **Parameter `integrated_base`** (Brian). True: the plinth is built on a 14mm 3" × 3" tile base with the usual edge clip slots, as one part. False: the plinth is built without the base and stands freely on the table or a tile. |
| 86 | 2026-12-19 | #39: bowl detail in the first version | **Smooth shallow dish with rim spikes only** (Brian). Ribs, rolled rim and lid go to follow-up issue #50. |
| 87 | 2026-12-19 | #39: share the plinth with braziers (#30) and covers (#41)? | **No, a bowl-only plinth for now** (Brian). Extract a shared module when #30 or #41 actually needs it. |
| 88 | 2026-12-19 | #39: what's in the bowl | **Empty dish** (Brian). Water, fire or plants come from paint or later issues. |
| 89 | 2026-12-19 | What do the image checkboxes in the component issue template mean? | **Unticked = still to make; ticked = made and attached.** The issue isn't done until every box that applies is ticked. The "before" box applies only when an existing component or sub-component changes, and is deleted for a brand-new part. Template reworded to say so (Brian: "sure"). |
| 90 | 2026-12-19 | Bug #54: the 2mm lip on the facade primitive | **Removed** (Brian): the lip may not suit every use, so the base facade stops flush with the walkway. `FACADE_LIP` is gone and `FACADE_H(h) = WALK_H(h)`: **90.2mm** tall, **39.4mm** low. Supersedes decision 31 and the "plain lip stays 2mm" part of decision 39; a sub-pattern that wants height above the walkway (spikes, trim) adds it itself. The tall facade's top end slot follows the top down 2mm (centre 71.15, was 73.15). |
| 91 | 2026-12-21 | Print check #3: do the facade back slots line up with the support? | **Yes** (Brian, print test): `facade_tall_full_plain` clipped to `support_tall_full` and the two align; the facade end slots (V2R1-11) take a clip. The "top stands 2mm proud" check no longer applies, since decision 90 removed the lip. Issue #3 closed. |
| 93 | 2026-12-21 | Is there an issue for 3x3 support structures? | **No, so two were opened** (Brian): #57 `support_tall_3x3` (3" × 3" × 3") and #58 `support_low_3x3` (3" × 3" × 1"), each a shared square base for parts like the #39 plinth and #41 towers. #12 (bottom sockets) is marked as blocking #57, #58, #6, #7 and #8. |
| 92 | 2026-12-21 | #6: how is `support_tall_half` built? | **The full support's frame at 3" length** (`support(HALF, SUPPORT_H_TALL)`), no new geometry. Along the 3" front and back the two 2" top corner pieces are clipped to 1.5" each, so they meet as one continuous top bar, and the 45° braces run from bottom-centre to the post at 1.5" up, ending where the gussets begin. One slot per row on the front and back (at 1.5"), two on each 6" side: 12 slots, 4 pegs, 4 bottom sockets. It clips beside a full support face to face and keeps the 3" pitch along a mixed run. |
| 95 | 2026-12-21 | Which issues block #13 (test mixed and staggered runs)? | **Every other v0.2 issue** (Brian): #6, #7, #8, #9, #10, #11, #12, #57 and #58, set with GitHub's blocked-by dependencies. Closed ones (#6, #12) are included so the list matches the whole release; they show as resolved. |
| 94 | 2026-12-21 | #7: what do the sides of `support_low_full` look like? | **The tall frame without braces or gussets** (Brian) (`support(MODULE, SUPPORT_H_LOW)`): at 1" the 1/2" bottom ring and 1/2" top corner pieces fill the height, so each 6" side is a ring with a 2" × 1/2" window in the middle, open at the top. Braces and gussets appear only when there is more than `FRAME_T` between ring and top pieces (`support_braced(H)`). One slot row at the tall bottom-row height (decision 36): 8 slots, 4 pegs, 4 bottom sockets. |

All design v2 open questions (P1–P7) resolved as of 2026-12-19.

## Proposed in the design doc (awaiting review)
- Four layers: core → Hive primitives → parts → catalogue; each depends only on layers below.
- ~~OpenLOCK slot geometry imported from the official template~~ — superseded by decision 9 (redraw natively).
- Curves are 90° quadrants with whole-cell radii (r = 2, 3, 4).
- Pointed arches as the support-free arch form.
- TDD via pytest on exported STLs (footprint, watertight, overhang, min feature, slot placement), run in GitHub Actions.
- Release plan R0–R6, R1 = walking skeleton + fit test.

## Open questions
Q1–Q6 resolved (decisions 6–11).

New, raised by decisions 7 + 9:
- ~~Q7~~ resolved (decision 12).
- ~~Q8~~ resolved (decision 13).

All open questions resolved as of 2026-12-18.

## R1 implementation decisions (pending Brian's review)
| # | Date | Question | Decision taken in R1 |
|---|------|----------|----------------------|
| R1-1 | 2026-12-18 | Where do the slot dimensions come from? | `clipcut()` in caitlynb/OpenSCAD-OpenLock (2017). Printable Scenery publishes them only as template STLs. That repo predates clip 5.4, so every dimension is marked UNVERIFIED until the fit test print. |
| R1-2 | 2026-12-18 | How does FIT_CLEARANCE apply to the slot? | As a delta from a 0.2mm baseline assumed to be in the source dims, so the default reproduces them exactly. |
| R1-3 | 2026-12-18 | The 14mm slot mouth roof exceeds the 10mm bridge rule | Allowed as the OpenLOCK exception; tests allow flat ceilings only inside echoed slot footprints. No break-off supports. |
| R1-4 | 2026-12-18 | How does a wall attach to the floor? | Wall is a separate piece standing on the floor surface; no clip between wall and floor in R1. |
| R1-5 | 2026-12-18 | Where are the wall ports? | Outer face only, one per cell. End ports are impossible: the 18mm slot chamber equals WALL_T and would break through both faces. **Superseded for wall ends by decision 15.** |
| R1-6 | 2026-12-18 | Floor build-up | 2mm stone top (floor surface at 8mm), border band 2mm wide × 0.8mm raised. The wall rests on the band, leaving a 0.8mm shadow gap along its inner foot. |
| R1-7 | 2026-12-18 | What does WALL_H_TALL measure? | The wall part's own height (76.2), from the floor surface up. |
| R1-8 | 2026-12-18 | Fit test contents | 1-cell floor with ports on two opposite edges plus a 1-cell wall stub 12mm tall with one port, 5mm apart (about 8.4 cm³). Uses official clips; no printed clip in R1. **Superseded by decision 14: the system needs its own printable clip.** |
| R1-9 | 2026-12-18 | Corner cells of floor tiles | Adjacent edge ports' chambers overlap at each corner cell; accepted for R1, to be checked on the fit test. |
| R1-10 | 2026-12-18 | Floor base infill | Solid base (no hollowing); slicer infill handles material use. |
| R1-11 | 2026-12-18 | Unused modules | `core/arc.scad` deferred to R4; `hive/` is a placeholder until R2. |

## V2 R1 implementation decisions (pending Brian's review)
| # | Date | Question | Decision taken in V2 R1 |
|---|------|----------|-------------------------|
| V2R1-1 | 2026-12-19 | Exact slot profile | Re-measured on PlinthSupport.stl: mouth 14 wide for 2mm; 0.25 step to 13.5; taper to 10.5 at depth 4.1; continues to a 10.0 **detent** at 5.0–5.9; steps back out to 10.5 to the 10.43 depth. Height 4.2. The detent is a barb the clip snaps past. |
| V2R1-2 | 2026-12-19 | Where does FIT_CLEARANCE apply? | Only to the clip and the peg hole. Slots keep the reference shape exactly (it already includes play). |
| V2R1-3 | 2026-12-19 | Clip shape | Slot profile shrunk by 0.2 on every side, including the detent notch: 13.6 × 20.46 × 3.8. The 10.1-wide tip passes the 10.0 detent with 0.05/side interference, so it snaps in; the 9.6 neck rests in the detent. |
| V2R1-4 | 2026-12-19 | Slot row heights | Bottom row centred 5.0 above the table (reference 5.03); top row centred 4.6 below the support top (reference 4.62), i.e. 71.6 on the tall support. Tile edge slots at mid-thickness (7.0). |
| V2R1-5 | 2026-12-19 | Overhang rule for slots | Overhangs inside a slot's envelope are exempt (roofs are bridges ≤ 14mm; the 0.25 steps are tiny ledges). Replaces R1's list of declared bridge heights. Everything else stays within 45°. |
| V2R1-6 | 2026-12-19 | Support frame details | Bottom ring and top corner pieces 12.7 tall; corner posts 12.7 square, full height; top corner pieces 2" along each side (clear the top slots by 5.7) with 45° gussets beneath; one 45° brace (10mm wide) from bottom-centre up toward each post on every side; open top and bottom (no floor). |
| V2R1-7 | 2026-12-19 | Peg and hole | Peg Ø5, 4 tall (2.5 cylinder + dome), centred 6.6 from both outer faces on the corner posts. Hole Ø5.4, 4.6 deep, teardrop section with its apex pointing up in print. |
| V2R1-8 | 2026-12-19 | Tile underside recesses (requested in the brief) | **Omitted.** In this design the support's top-row clips sit 2.5mm below the support top, so nothing protrudes for the tile to clear, and recesses at the slot positions would cut into the tile's own edge slots. Can be added if the fit test shows a need. |
| V2R1-9 | 2026-12-19 | Paving pattern | 4 × 4 slabs on a 1.5" pitch; 3mm raised border band; slab field recessed 0.8 with a 45° chamfer; 1mm V-grooves (45° flanks) between slabs; groove ends tapered at 45° so they print on edge. Painted (decision 11). |
| V2R1-10 | 2026-12-19 | Tile print edge | Stands on its use y = 0 edge with the paving facing −Y in print. |
| V2R1-11 | 2026-12-19 | Facade end slots | On edge, centred in the 15mm depth (y = 7.5, leaving 5.4 of plastic each side), centred 0.75" (19.05) above the bottom and 0.75" below the top (73.15). |
| V2R1-12 | 2026-12-19 | Fit test contents | 2 flat-slot coupons (18 × 12.5 × 10), 2 on-edge coupons (9 × 12.5 × 24), a peg coupon and a hole coupon (stood on edge like the tile), 9.6 cm³. Print 3 clips separately. |
| V2R1-13 | 2026-12-19 | Test frames | slot_at() echoes each slot in the part's use frame and in the print frame (catalogue.scad sets $print_tf per part); assembly tests use the use frame, and overhang and material tests use the print frame. |
