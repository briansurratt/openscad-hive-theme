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
| R1-5 | 2026-12-18 | Where are the wall ports? | Outer face only, one per cell. End ports are impossible: the 18mm slot chamber equals WALL_T and would break through both faces. |
| R1-6 | 2026-12-18 | Floor build-up | 2mm stone top (floor surface at 8mm), border band 2mm wide × 0.8mm raised. The wall rests on the band, leaving a 0.8mm shadow gap along its inner foot. |
| R1-7 | 2026-12-18 | What does WALL_H_TALL measure? | The wall part's own height (76.2), from the floor surface up. |
| R1-8 | 2026-12-18 | Fit test contents | 1-cell floor with ports on two opposite edges plus a 1-cell wall stub 12mm tall with one port, 5mm apart (about 8.4 cm³). Uses official clips; no printed clip in R1. |
| R1-9 | 2026-12-18 | Corner cells of floor tiles | Adjacent edge ports' chambers overlap at each corner cell; accepted for R1, to be checked on the fit test. |
| R1-10 | 2026-12-18 | Floor base infill | Solid base (no hollowing); slicer infill handles material use. |
| R1-11 | 2026-12-18 | Unused modules | `core/arc.scad` deferred to R4; `hive/` is a placeholder until R2. |
