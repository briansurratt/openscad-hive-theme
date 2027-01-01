# Hive Rampart Terrain System — Design v2

Status: **R0 complete**, all design questions resolved (decisions 16–40)
Date: 2026-12-19
Decision log: `decision-log.md` (this version follows decisions 16–33)
Reference system: `reference-plinth-system.md`
Superseded: `hive-rampart-system-design-v1-superseded.md` (interior/dungeon model)

## 1. Purpose

A parametric OpenSCAD library for **exterior** 28–32mm tabletop terrain in the style of the jade Hive ramparts from *Destiny 2: The Witch Queen*. Miniatures fight on two levels: on the ground outside the walls, and on walkways along the rampart tops (decision 17).

The structure follows the supplied reference system as a pattern, not as a compatibility target (decision 23):

- an unthemed **support** carries the load,
- a **walkway tile** sits on top of it,
- a themed **facade** clips onto the front of the support, and
- printed **clips** make every side-to-side join.

## 2. Constraints

| Constraint | Decision |
|---|---|
| FDM, PLA, support-free, stylized detail (overhangs within 45°) | Given, 4 |
| 28–32mm scale | 1 |
| Exterior play surface on two levels, linked by stairs or ramps | 16, 17 |
| Pieces stand directly on the table, or on optional ground tiles | 18 |
| Walkway tiles sit on supports, held in place by pegs and holes | 19 |
| Facade ends join with clips; slots turned on edge at the ends | 15, 20 |
| Two platform heights: supports 3" and 1" tall | 24 |
| Separate supports and facades for each height; no shared parts | 25 |
| One set of walkway tiles for both heights | 26 |
| 6" module, plus 3" half-length pieces | 27 |
| Walkway tile 14mm thick | 28 |
| Push-fit clip slots, as in the reference | 29 |
| Parapet built into the facade, flush with the walkway surface (no lip in the primitive) | 30, 90 |
| Facade body at least 15mm thick; each sub-pattern adds relief on top | 32 |

## 3. Assembly

```mermaid
flowchart TB
    T[Walkway tile<br/>6" or 3" · 14mm thick] -- holes over pegs --> S
    S[Support<br/>tall 3" or low 1"<br/>6" or 3" long] -- clips: back slots --> F
    F[Facade<br/>Hive sub-pattern<br/>tall or low] -- clips: end slots --> F2[next facade]
    S -- clips: side slots --> S2[next support]
    T -- clips: edge slots --> T2[next tile]
```

Cross-section through the front of a rampart (tall height):

```text
  facade lip  2mm  ┐
  ─────────────────┤ walkway surface   90.2
  walkway tile 14  │                   76.2
  ─────────────────┤ top of support
                   │
  support 76.2     │ facade body ≥15mm + relief (sub-pattern)
                   │
  ─────────────────┘ table / ground tile  0
     support │ facade
```

## 4. Dimensional standard

Every system dimension comes from `core/standard.scad`.

| Constant | Value | Source |
|---|---|---|
| `GRID` | 25.4 | decision 6 |
| `MODULE` | 6 × `GRID` = 152.4 | 27 |
| `HALF` | 3 × `GRID` = 76.2 | 27 |
| `SUPPORT_H_TALL` | 3 × `GRID` = 76.2 | 24 |
| `SUPPORT_H_LOW` | 1 × `GRID` = 25.4 | 24 |
| `TILE_T` | 14 | 28 |
| `WALK_H(h)` | `h + TILE_T` → 90.2 / 39.4 | 24, 28 |
| `FACADE_H(h)` | `WALK_H(h)` → 90.2 / 39.4 | 90 |
| `FACADE_BODY` | 15 (minimum) | 32 |
| `FRAME_T` | 12.7 default, parameter (reference uses 12.66) | 35 |
| `SLOT_MOUTH_W` | 14.0 | reference, 29 |
| `SLOT_MOUTH_D` | 2.0 | reference |
| `SLOT_NECK_W` | 10.0 | reference |
| `SLOT_TAPER_END` | 5.9 (depth where the taper meets the neck) | reference |
| `SLOT_D` | 10.43 | reference |
| `SLOT_H` | 4.2 | reference |
| `SLOT_PITCH` | 3 × `GRID` = 76.2, first slot at 1.5" from a module end | 34 |
| `PEG_D` / `PEG_H` / `PEG_INSET` | ~5 / ~4 / ~6 (from the reference; dome-tipped) | reference |
| `FIT_CLEARANCE` | 0.2 (one knob for every mating surface) | — |
| `OCT_PITCH` | 0.5 × `GRID` = 12.7 (octagon paving) | 46 |
| `OCT_GROOVE_W` / `OCT_GROOVE_D` | 2.0 / 1.0, parameters (width ≥ 2 × depth) | 50 |
| `OCT_DOT_DROP` | 0.6 | 49 |
| `FLUTE_PITCH` / `FLUTE_RIB_W` | 0.75 × `GRID` = 19.05 / 3.2 | 104 |
| `FLUTE_RIB_D` / `FLUTE_STEP` / `FLUTE_RELIEF` | 4.5 / 1.5 / 6.0 | 104 |
| `FLUTE_FOOT` | 13 (rib thickness at the table) | 106 |
| `MIN_FEATURE`, `MAX_OVERHANG` | 1.6, 45° | 4 |

**Clip** (derived): two mirror-image tapered halves, each matching the slot minus `FIT_CLEARANCE`. About 20.9 long, 14 wide at the middle, 4.2 − 2 × clearance thick.

## 5. Components

### 5.1 Clip

A flat, symmetric key printed flat on the bed. The same clip fits every slot, whether the slot lies flat or stands on edge.

### 5.2 Supports (one family per height)

| Part | Size (L × D × H) | Notes |
|---|---|---|
| `support_tall_full` | 6" × 6" × 3" | Open frame: bottom ring, corner posts, top ring, 45° braces on the open sides (like the reference) |
| `support_tall_half` | 3" × 6" × 3" | Half-length frame |
| `support_low_full` | 6" × 6" × 1" | Ring frame; too short for braces |
| `support_low_half` | 3" × 6" × 1" | Half-length ring frame |
| `support_tall_3x3` | 3" × 3" × 3" | Square frame, a shared base for 3x3 parts (#39, #41) |
| `support_low_3x3` | 3" × 3" × 1" | Square ring frame, the low 3x3 base |

All of them have corner pegs on top, and clip slots on all four outer faces at `SLOT_PITCH`. The tall supports have two rows of slots (near the bottom and near the top). The low supports have one row at the tall support's bottom-row height (decision 36), so a low support can clip beside a tall one.

### 5.3 Walkway tiles (shared by both heights)

| Part | Size | Notes |
|---|---|---|
| `tile_full` | 6" × 6" × 14 | Peg holes underneath at the corners; edge slots at mid-thickness at `SLOT_PITCH`; recesses underneath for clearance over the support's top clips (as in the reference) |
| `tile_half` | 3" × 6" × 14 | |

The top surface is octagon-and-dot (4.8.8) paving on a 0.5" pitch: 12 × 12 octagons per full tile, 6 × 12 per half, with the dots sunk 0.6mm for jade accents. There is no raised border; the pattern runs edge to edge and continues seamlessly across tile joints (decisions 46–50). Painted (decision 11). Background: `docs/explore-octagon-paving.md`.

### 5.4 Facades (one family per height)

Naming: `facade_{tall|low}_{full|half}_{pattern}`.

- **Back:** flat, with slot rows that line up with the support's slots, so a clip bridges the two.
- **Ends:** slots turned on edge, for facade-to-facade joins (decision 15).
- **Height:** `FACADE_H(h)`, flush with the walkway. The primitive has no lip; a sub-pattern that wants to stand proud of the walkway adds that height itself (decision 90).
- **Body:** at least 15mm thick, with relief added by the sub-pattern.

Sub-patterns come from the kit sheet. Each one sets its own extra depth (decision 32).

| Sub-pattern | Kit sheet source |
|---|---|
| `plain` | Flat panels |
| `fluted` | Vertical fluting on most wall panels: 8 pointed flutes per 6", half a rib at each end, 21mm cap band, front tapering to 13mm at the foot with a base strip 1.5mm proud; tall (3") facades only (decisions 104–106) |
| `panelled` | Walls with deep pointed niches: 4 niches per 6" segment, on 6" tall facades only; after launch (#15, decisions 107–108) |
| `window` | Stained-glass windows, carved in relief (decision 10); four styles on the sheet, after launch (#17, decision 109) |
| `ridged_texture` | Mostly flat wall: 8 bays per 6", 4 per 3", split by spikes 1/3 of the height at top and bottom, 2mm wide and 3mm proud at the edge, tapering to flush, with 3 half-size ridges (1mm wide, 1.5mm proud, 2/3 as long) in each bay; both heights (#18, decisions 110–117) |
| `spiked` | Low facades only: 4 ribs per 3", made of tapered spikes that stand proud of a flare at the top and foot and meet at mid-height, with a smaller spike halfway between; scalloped edges, flat top; large spikes 6mm out at the top, foot 7.2mm; quarter-circle flare at the foot, shallow arc at the top; optional blunt top and foot edges, off by default (#19, decisions 118–126) |

Hive shapes live in `hive/` as shape modules that don't know about the grid: paving, flutes and tapered spikes now (a fine rib is a half-size spike), and the pointed arch and inset panel with the facades that need them (#15, #17). They are the same primitives as in v1, §4.2.

### 5.5 Later families

- **Corners:** L-shaped inside and outside corner facades for each v0.3 sub-pattern (R4, decision 127). v0.4 makes them with 3" legs only; 6" legs are deferred to the milestone "v2.0 corners with six inch legs" (decision 129):

  | Sub-pattern | Heights | Inside, 3" legs | Outside, 3" legs | Inside, 6" legs (later) | Outside, 6" legs (later) |
  |---|---|---|---|---|---|
  | `fluted` | tall | #86 | #87 | #94 | #95 |
  | `ridged_texture` | tall and low | #88 | #89 | #96 | #97 |
  | `spiked` | low | #90 | #91 | #98 | #99 |

  A corner post, one per height, lets any two sub-patterns meet at an outside corner (#93, decision 128).

- **Curves:** curved supports, facades and tiles on 6" radii (R5).

Corners and curves were explored in `docs/explore-corners-curves.md` (decisions 61–79):

- **Corners need no new supports.** Outside corners: a corner post per height (one end clip from each facade, at alternating heights), or an outside L facade with 6" or 3" legs. Inside corners: an inside L facade with 6" or 3" legs. The 6" legs are deferred to v2.0 (decision 129).
- **Curves in v0.5:** first a 3" round corner (3" × 3" support rounded at r = 63.7mm, arc facade with 12.5mm straight ends) and a 180° end cap (two of the 3" pieces), then the 6" round corner (quarter disc, one arc slot at 45°). Paving is the straight octagon grid clipped to the curve.
- **Later:** concave (inside) round corners (pinned) and the 2x2 sweep (Post launch, #36).
- **Low facades** use an end-slot inset of about 10mm (decision 63).
- **Level links:** stairs and ramps from the ground up to the walkway, and between the low and tall levels (decision 17; R6).
- **Dressing:** lanterns and braziers (R7).

## 6. Joins

| Join | Mechanism |
|---|---|
| Support ↔ support | Clips in the slots on the touching side faces |
| Facade ↔ support | Clips bridging the facade's back slots and the support's front slots |
| Facade ↔ facade | Clips in the end slots turned on edge |
| Tile ↔ support | Pegs on the support, holes in the tile |
| Tile ↔ tile | Clips in the edge slots |
| Anything ↔ ground tile | Optional; pieces also stand alone on the table (decision 18) |

Because the slot pitch is 3", full and half pieces can be mixed in a run and their slots still line up (P1).

## 7. Printing

- Supports print as they are used (open frame, braces at 45°).
- The clip prints flat.
- Tiles print standing on edge, like the reference (decision 38). Paving texture and underside recesses follow the 45° rule in that orientation.
- Facades print standing upright on their bottom edge (decision 37). All relief stays within the 45° overhang rule.

## 8. Code structure (reusing the R1 harness)

```text
hive-ramparts/
├── catalogue.scad              part= selector
├── core/   standard.scad  grid.scad  slot.scad  peg.scad  clip.scad
├── hive/   octagon_paving.scad  flute.scad  spike.scad  spiked_relief.scad  (later: arch.scad  panel.scad)
├── parts/  supports/  tiles/  facades/  test/
├── tests/  specs.yaml  test_geometry.py  test_assembly.py  checks.py  conftest.py
├── tools/  render_all.sh
└── .github/workflows/build.yml
```

What carries over from R1: the pytest harness (render once, footprint, height, watertight, overhang, echo-parsed slot placement, render time), the catalogue pattern, the constants parser and CI. What gets replaced: the OpenLOCK-chamber `openlock.scad` becomes the push-fit `slot.scad`, and the floor and wall parts go.

New tests:

| Test | Checks |
|---|---|
| Assembly alignment | In a shared frame, every facade back slot coincides with a support front slot, and every tile peg hole with a support peg |
| Heights | Facade top = support + `TILE_T` (flush with the walkway), for both heights |
| Mixed runs | Slots on full and half pieces fall on the 3" pitch, including facades staggered 3" across a support joint (decision 40) |
| Clip fit | Clip dimensions = slot − clearance on every side |
| Slot material | At least `MIN_FEATURE` of plastic around every slot, including on-edge end slots in a 15mm body |

## 9. Release plan

```mermaid
flowchart LR
    R0[R0 · Design v2<br/>this doc] --> R1[R1 · Fit test + tall skeleton<br/>clip · slot samples · support_tall_full<br/>tile_full · facade_tall_full_plain]
    R1 --> R2[R2 · Low height + halves]
    R2 --> R3[R3 · Hive sub-patterns<br/>fluted · ridged texture · spiked]
    R3 --> R4[R4 · Corners<br/>3 sub-patterns × inside and outside<br/>3-inch legs · corner post]
    R4 --> R5[R5 · Curves]
    R5 --> R6[R6 · Stairs & ramps]
    R6 --> R7[R7 · Dressing]
```

## 10. Open questions (to settle one at a time)

- ~~**P1**~~ Resolved (decision 34): 3" pitch, first slot 1.5" from each end.
- ~~**P2**~~ Resolved (decision 35): `FRAME_T` parameter, default 12.7mm.
- ~~**P3**~~ Resolved (decision 36): one row, at the tall support's bottom-row height, so low and tall pieces clip side by side.
- ~~**P4**~~ Resolved (decision 37): standing upright.
- ~~**P5**~~ Resolved (decision 38): on edge.
- ~~**P6**~~ Resolved (decision 39): spikes may rise above the lip on some sub-patterns, up to about 1".
- ~~**P7**~~ Resolved (decision 40): both. Matched by default, staggered by 3" also allowed.

All open questions are resolved. Next step: R1 (fit test + tall walking skeleton).
