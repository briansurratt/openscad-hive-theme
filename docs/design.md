# Hive Rampart Terrain System — Design

Status: **R0 complete**, all design questions resolved (no code yet)
Date: 2026-12-18
Decision log: `decision-log.md`

## 1. Purpose

A parametric OpenSCAD library for building 28–32mm tabletop terrain in the style of the jade Hive ramparts from *Destiny 2: The Witch Queen*. Every piece clips into the OpenLOCK / OpenForge ecosystem, so it can be mixed with terrain you already own.

The reference sheet has seven families of parts. This library aims to cover all of them, delivered in small, printable releases.

## 2. Constraints (from the decision log)

| Constraint | Source |
|---|---|
| FDM printer, PLA | Given |
| 28–32mm tabletop wargaming scale | Decision 1 |
| OpenLOCK clips for every join | Decision 2 |
| OpenForge layout: 1" grid, standard bases, walls on tile edges, curves in whole grid squares | Decision 3 |
| Support-free, stylized detail: overhangs ≥ 45°, sturdy enough for table use | Decision 4 |
| Design first, then small iterative releases | Decision 5 |

## 3. Dimensional standard

Every dimension is derived from a small set of constants in `core/standard.scad`. No part file contains a raw number that describes the system (only local shape ratios).

| Constant | Proposed value | Notes |
|---|---|---|
| `GRID` | 25.4 mm | OpenLOCK inch spec (decision 6). |
| `BASE_H` | 6.0 mm | OpenForge bases must fit within 6.5 mm. |
| `WALL_T` | 18 mm | Wall sits fully inside the tile, flush with its outer edge, OpenForge edge-wall style (decision 7). Corridors walled on both sides are ≥ 3 cells wide (decision 12). |
| `WALL_H_TALL` | 3 × `GRID` = 76.2 mm | "Tall" rampart walls, above the base (decision 8). |
| `WALL_H_SHORT` | 1 × `GRID` = 25.4 mm | "Short" rampart / parapet-height walls (decision 8). |
| `CLIP_*` | published | Clip slot geometry is **redrawn natively in OpenSCAD** for clip v5.4 from published dimensions, and verified by the fit test (decisions 9, 13). |
| `MIN_FEATURE` | 1.6 mm | Smallest spike tip or fin thickness (4 perimeters at 0.4 mm). |
| `MAX_OVERHANG` | 45° | Measured from vertical. Enforced by tests. |
| `FIT_CLEARANCE` | 0.2 mm | One tuning knob for your printer, applied to every mating surface. |

## 4. Architecture

Four layers. Each layer may depend only on the layers below it.

```mermaid
flowchart TD
    subgraph L4[Catalogue]
        CAT[catalogue.scad<br/>part= selector for CLI export]
    end
    subgraph L3[Parts]
        WALL[walls/*.scad<br/>straight · arched · window · door]
        CURVE[curves/*.scad<br/>curved walls · curved floors]
        TRIM[trim/*.scad<br/>parapets · cornices · corners]
        FLOOR[floors/*.scad<br/>square & curved tiles]
        BUTT[structure/*.scad<br/>buttresses · ribs]
        DRESS[dressing/*.scad<br/>lanterns · braziers]
    end
    subgraph L2[Hive primitives]
        ARCH[hive_arch<br/>pointed arch profile]
        FLUTE[flute_band<br/>vertical fluting]
        SPIKE[spike_row<br/>thorn trim]
        RIB[rib<br/>organic buttress profile]
        PANEL[inset_panel<br/>recessed panel]
    end
    subgraph L1[Core]
        STD[standard.scad<br/>constants]
        GRIDM[grid.scad<br/>place on grid · edge · corner]
        CONN[openlock.scad<br/>clip slot negatives]
        BASE[base.scad<br/>OpenForge base footprint]
        ARC[arc.scad<br/>sweep 2D profile along a grid-radius arc]
    end

    CAT --> WALL & CURVE & TRIM & FLOOR & BUTT & DRESS
    WALL --> ARCH & FLUTE & SPIKE & PANEL
    CURVE --> ARC & FLUTE & SPIKE
    TRIM --> SPIKE & ARC
    BUTT --> RIB
    FLOOR --> BASE
    WALL & CURVE & TRIM & FLOOR --> CONN & GRIDM
    ARCH & FLUTE & SPIKE & RIB & PANEL --> STD
    CONN & GRIDM & BASE & ARC --> STD
```

### 4.1 Core (L1)

- **`standard.scad`** contains only constants (§3). Your local overrides go in `local.scad` (git-ignored), e.g. a different `FIT_CLEARANCE`.
- **`grid.scad`** has placement helpers: `on_cell(x, y)`, `on_edge(x, y, side)`, `on_corner(x, y)`. Every part puts itself on the grid with these, never with raw `translate`.
- **`openlock.scad`** provides `openlock_slot()` as a negative for `difference()`, plus `openlock_slots_along(len_cells)` for the standard spacing. The slot is drawn from named dimension constants (no imported STL), so `FIT_CLEARANCE` applies to it like every other mating surface.
- **`base.scad`** gives the OpenForge base footprint for an N×M cell area, with slots placed.
- **`arc.scad`** has `sweep_arc(r_cells, angle)`, which runs `rotate_extrude` on any 2D wall profile so curved parts reuse the same profiles as straight ones.

### 4.2 Hive primitives (L2)

These are the stylistic vocabulary. Each one is a pure shape module with no knowledge of the grid, and each one is support-free by construction.

| Primitive | What it is | Why it prints without supports |
|---|---|---|
| `hive_arch(w, h, point)` | Pointed (Gothic) arch made from two offset circles; `point` sets how sharp it is | A pointed arch's sides stay steeper than 45° all the way to the apex when `point` ≥ ~0.5. A round arch would not. |
| `flute_band(w, h, n)` | Vertical grooves, like the fluted columns on every wall in the sheet | Vertical grooves have no overhang. |
| `spike_row(len, pitch, h)` | Row of thorns along a top edge | Thorns point up or out, with undersides chamfered to 45°. |
| `rib(h, depth, curve)` | Tapered organic buttress profile, extruded | The profile is built so its underside never goes past 45°. |
| `inset_panel(w, h, depth)` | Recessed rectangle with a pointed top | The top recess is a 45° chamfer, not a flat ceiling. |

### 4.3 Parts (L3)

Each part is a module that takes grid units (`cells`), plus a few style switches. Every part gets OpenLOCK slots automatically wherever it meets the grid.

### 4.4 Catalogue (L4)

`catalogue.scad` has a single `part = "wall_straight_2"` variable and a lookup that renders one part. This is the only entry point that the CLI and CI use:

```sh
openscad -o out/wall_straight_2.stl -D 'part="wall_straight_2"' catalogue.scad
```

## 5. Part catalogue

How the rows of the reference sheet map to parts. Sizes are in grid cells (1 cell = 1").

### 5.1 Walls (sheet rows 2–3)

| Part id | Footprint | Variants |
|---|---|---|
| `wall_straight_{1,2,3,4}` | n cells × `WALL_T`, inside the tile edge | `height = tall / short`, `face = plain / fluted / panelled` |
| `wall_arch_{2,3}` | n × `WALL_T` | Open archway (doorway). Arch made with `hive_arch`. |
| `wall_window_{1,2}` | n × `WALL_T` | Pointed window carved in relief for painting, the "stained glass" (decision 10). No through-hole. |
| `wall_corner_{in,out}` | 1 × 1 | Inside and outside 90° corners |
| `wall_end` | `WALL_T` × `WALL_T` | Cap for a wall run that stops |

### 5.2 Curves (sheet rows 2–4, right side)

Curves are quarter circles (90°) whose radius is a whole number of cells, so both ends land on grid edges and take normal OpenLOCK slots.

| Part id | Footprint | Notes |
|---|---|---|
| `wall_curve_r{2,3,4}` | r × r quadrant | Concave and convex faces both get detail; `height = tall / short` |
| `floor_curve_r{2,3,4}` | r × r quadrant | Curved floor tile that matches the wall radius |
| `trim_curve_r{2,3,4}` | r × r | Curved parapet cap |

```mermaid
flowchart LR
    A[2×2 square tile] -- edge slot --> B[wall_curve_r2]
    B -- edge slot --> C[wall_straight_2]
    B -. sits on .-> D[floor_curve_r2]
```

### 5.3 Trim and cornices (sheet rows 1, 5–6)

| Part id | Notes |
|---|---|
| `parapet_{1,2,3,4}` | Spiked cap that sits on top of a wall. Joins with OpenLOCK top-locking pins so it stacks. |
| `parapet_corner_{in,out}`, `parapet_t` | Matching joints |
| `cornice_{1,2}` | Overhanging ledge. The overhang is a 45° corbel underneath, which matches the sheet's bracketed ledges and needs no support. |

### 5.4 Structure (sheet left side)

| Part id | Notes |
|---|---|
| `buttress_{full,half}` | Attaches to a wall face with an OpenLOCK side clip; printed lying on its side |
| `rib_strut_y` | The large Y-shaped strut, split into two halves with a pin joint so each half prints flat |

### 5.5 Floors (sheet bottom left)

| Part id | Notes |
|---|---|
| `floor_{1x1,2x2,2x4,3x2,3x4,4x4}` | Flat stone top with a raised border band, printed in one colour and painted mauve / jade (decision 11) |
| `floor_curve_r*` | See §5.2 |

### 5.6 Dressing (sheet top)

`lantern_hanging` and `brazier`. These are scatter terrain with no clips. Lanterns hang from a hook that fits a slot in the cornice. **Lowest priority.**

## 6. Printing rules

1. **Print orientation is part of the design.** Each part declares its print orientation, and the catalogue renders it that way. Walls print standing upright on their base edge. Buttresses and struts print lying flat.
2. **No overhang past 45°** except bridges ≤ 10 mm (for example, the top of an OpenLOCK slot, which the official templates handle with break-off supports).
3. **Spike tips** are never thinner than `MIN_FEATURE`. Thorns are blunted by design, so they survive being handled on the table.
4. **Elephant's foot:** a 0.4 × 45° chamfer on every bottom edge that mates with another part.
5. **One clearance knob:** every mating surface uses `FIT_CLEARANCE`.

## 7. Testing strategy (TDD)

OpenSCAD has no test runner, so tests run against exported geometry in Python (pytest + `numpy-stl` / `trimesh`). The loop for every part: **write the spec test → see it fail (no part) → build the module → green → refactor the primitives.**

| Test | What it checks | How |
|---|---|---|
| Footprint | The bounding box matches the expected cells × `GRID` (± tolerance) | Bounding box of the STL |
| Height | Matches `WALL_H_TALL` / `WALL_H_SHORT` / `BASE_H` | Bounding box of the STL |
| Watertight | Mesh is manifold and closed | `trimesh.is_watertight` |
| Overhang | No downward-facing area steeper than `MAX_OVERHANG`, except at z=0 and declared bridges | Face-normal angle analysis, area-weighted |
| Min feature | No wall thinner than `MIN_FEATURE` | Sampled ray thickness at a grid of points |
| Connector placement | Slot negatives sit exactly on grid edges | Echo slot positions from OpenSCAD (`echo()` → parse stderr), assert they are multiples of `GRID` |
| Render budget | Each part renders in < 60 s | Time the CLI call |

Specs live as data, so adding a part is one row in a table plus a module:

```yaml
# tests/specs.yaml
wall_straight_2:
  footprint_mm: [2 * GRID, WALL_T]
  height: WALL_H_TALL
  slots: 2
```

**CI:** a GitHub Actions workflow installs OpenSCAD headless, renders the catalogue, runs pytest, and uploads STLs as build artifacts. A green build means every part is printable by these rules.

**Physical test:** each release includes a `fit_test` plate (a corner of a floor, a wall stub and a clip) that prints in under 30 minutes, to tune `FIT_CLEARANCE` before committing to long prints.

## 8. Repository layout

```text
hive-ramparts/
├── README.md
├── decision-log.md
├── catalogue.scad
├── core/        standard.scad  grid.scad  openlock.scad  base.scad  arc.scad
├── hive/        arch.scad  flute.scad  spike.scad  rib.scad  panel.scad
├── parts/       walls/  curves/  trim/  floors/  structure/  dressing/
├── tests/       specs.yaml  test_geometry.py  conftest.py
├── tools/       render_all.sh
└── .github/workflows/build.yml
```

## 9. Release plan

Each release is small, printable, and ends with a test print.

```mermaid
flowchart LR
    R0[R0<br/>This design] --> R1[R1 Walking skeleton<br/>core + 2×2 floor + wall_straight_2<br/>+ fit_test + CI]
    R1 --> R2[R2 Wall family<br/>arch · window · fluted · half height]
    R2 --> R3[R3 Joints & trim<br/>corners · ends · parapets · cornices]
    R3 --> R4[R4 Curves<br/>sweep_arc · curved walls/floors/trim]
    R4 --> R5[R5 Structure<br/>buttresses · Y strut]
    R5 --> R6[R6 Dressing<br/>lanterns · braziers]
```

## 10. Open questions

Q1–Q6 are resolved (decision log 6–11). Two new questions came out of those answers:

- ~~**Q7**~~ Resolved (decision 12): corridors walled on both sides are at least 3 cells wide (40.2 mm clear).
- ~~**Q8**~~ Resolved (decision 13): slot dimensions come from published sources, confirmed by the R1 fit test.

No open questions remain. The first R1 task is to research and record the v5.4 slot dimensions in `core/openlock.scad`, with the source cited in a comment.

## 11. Note on the source art

The reference is Bungie's art. This library recreates the *style* with original geometry, which is fine for personal terrain. If you ever publish the models, describe them as "Hive-inspired gothic ramparts" and leave out Bungie names and logos.
