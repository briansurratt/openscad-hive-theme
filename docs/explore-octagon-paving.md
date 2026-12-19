# Exploration: octagon-and-dot paving for walkway tiles

Branch: `explore/octagon-paving`, merged to `master`. Date: 2026-12-19.
Status: **adopted at a 0.5" (12.7mm) pitch**, not the 1" recommended below, because Brian's games measure absolute distances, so grid alignment doesn't matter (decisions 45–50). The open questions in this doc are resolved in the decision log. Preview images are in `docs/images/paving/`.

## 1. Geometry of the 4.8.8 tiling

The truncated square tiling uses regular octagons on a square lattice, with small squares ("dots", turned 45°) filling the gaps.

```text
      ___       ___
     /   \ ◇   /   \        p  = lattice pitch (octagon centre to centre)
    |  O  |   |  O  |       s  = tiling edge = p (√2 − 1) ≈ 0.4142 p
     \___/ ◇   \___/        octagon across-flats (tiling) = p
      ___       ___         dot = square of side s, centred on lattice cell corners
     /   \ ◇   /   \
    |  O  |   |  O  |
```

The grooves are 45° V-grooves of depth `d` and top width `g = 2d`, centred on every edge of the tiling. Each stone is the tiling cell inset by `g/2`:

| Quantity | Formula |
|---|---|
| Octagon stone across-flats | `p − g` |
| Octagon stone side | `(p − g)(√2 − 1)` |
| Dot stone side | `s − g = p(√2 − 1) − g` |
| Dot stone diagonal | `(s − g)·√2` |
| Groove (line) width | `g = 2d`, at least `MIN_FEATURE` = 1.6 |

**Phase.** The lattice centres sit at `(p/2 + i·p, p/2 + j·p)` from the tile corner. When `p` divides the tile size evenly, every tile edge runs along a groove centre line and through dot centres:

- each tile edge carries half grooves and half dots, with a quarter dot at each corner;
- a neighbouring tile completes them, so the pattern continues across the joint without a break;
- the joint line sits in a groove except where it crosses the small dots.

Phasing the edges through octagon centres instead would split every edge octagon in half, putting a crack across the big stones, so it was rejected.

**Pitches that fit.** For a clean, seamless fit, `p` must divide both 152.4 (full tile) and 76.2 (half tile). That means `p = 76.2 / n`:

| n (per half tile) | p (mm) | Grid relation | Full tile | Half tile |
|---|---|---|---|---|
| 2 | 38.1 | 1.5" | 4 × 4 | 2 × 4 |
| 3 | **25.4** | **1"** | 6 × 6 | 3 × 6 |
| 4 | 19.05 | 0.75" | 8 × 8 | 4 × 8 |
| 5 | 15.24 | 0.6" | 10 × 10 | 5 × 10 |
| 6 | 12.7 | 0.5" | 12 × 12 | 6 × 12 |

50.8mm (2") and 30.48mm (1.2") divide the full tile (3 and 5 repeats) but not the half tile (1.5 and 2.5), so the half tile would end mid-pattern. Both were rejected.

## 2. Candidates

Groove `g` = 2.0 (depth 1.0), dots sunk 0.6 below the octagons.

| p | Octagon stone AF | Dot stone (side / diag) | Full / half | Edges and joints | Against a 25mm base |
|---|---|---|---|---|---|
| 38.1 (1.5") | 36.1 | 13.8 / 19.5 | 4×4 / 2×4 | Seamless; half dots on edges | Big flagstones; a base sits well inside one octagon. Same scale as today's slabs. |
| **25.4 (1")** | **23.4** | **8.5 / 12.1** | **6×6 / 3×6** | **Seamless; octagon centres = 1" grid square centres** | **One octagon per base; reads as a movement grid** |
| 19.05 (0.75") | 17.05 | 5.9 / 8.3 | 8×8 / 4×8 | Seamless | Fine paving texture; a base covers about 1.5 octagons; no grid reading |
| 15.24 | 13.2 | 4.3 / 6.1 | 10×10 / 5×10 | Seamless | Busy; small dots |
| 12.7 (0.5") | 10.7 (11.1 with g = 1.6) | 3.3 / 4.6 (3.7 / 5.2) | 12×12 / 6×12 | Seamless | Texture only; dots near the printable limit |

**Border change.** The prototype drops the 3mm raised border and the 0.8mm field recess. A raised border would put a 6mm plain strip at every joint and break the pattern. The stone tops stay at `TILE_T`, so the walkway height (90.2 / 39.4) doesn't change. The groove floor is at 13.0, leaving 3.9mm of plastic above the edge slots (top at 9.1).

## 3. Prototype

- `hive/octagon_paving.scad`: `octagon_paving(L, D, p, d, dot_drop)`. Each stone is a 45° frustum (a hull of its top polygon and the same polygon offset outward by its own height), so neighbouring stones meet at the groove floor and form true V-grooves. The result is clipped to the tile outline.
- `parts/tiles/tile.scad`: `tile_octagon(L, p, d, dot_drop)`. Shared edge slots and peg holes are factored into `tile_features()`, which `tile()` uses too.
- `core/standard.scad`: `OCT_GROOVE_D = 1.0`, `OCT_DOT_DROP = 0.6`.
- Catalogue parts: `tile_full_oct381`, `tile_full_oct254`, `tile_full_oct1905`, `tile_half_oct254`, all printed on edge like `tile_full`.

**Print orientation (on edge, use +Y = print up).** Groove flanks along the use-X axis face down at exactly 45°. The diagonal flanks and the dot walls are 30° from vertical, and the flanks along use-Y face sideways. There are no flat ceilings. The worst measured overhang on the paving is **44.97°** for every variant.

### Results

| Part | Render | Faces | Volume | Watertight | Max paving overhang |
|---|---|---|---|---|---|
| `tile_full_oct381` | 2 s | 2,068 | 317.0 cm³ | yes | 44.97° |
| `tile_full_oct254` | 4 s | 3,192 | 316.4 cm³ | yes | 44.97° |
| `tile_full_oct1905` | 6 s | 4,724 | 315.8 cm³ | yes | 44.97° |
| `tile_half_oct254` | 2 s | 2,064 | 157.0 cm³ | yes | 44.97° |

The full suite passes, 120 tests, including the 4 new specs with 12 checks each: render budget, no warnings, origin, footprint, height, watertight, overhang, slot count and pitch, slot material, holes. Today's `tile_full` uses 302.9 cm³, so the octagon tiles use about 4–5% more plastic because they have no recessed field.

Previews are in `out/explore/`:
- `preview_compare.png`: 38.1 | 25.4 | 19.05, each with a 25mm base;
- `preview_oct*.png`: each candidate on its own;
- `preview_oct254_pair.png` and `preview_oct1905_pair.png`: two tiles with a 0.4mm gap, showing the joint.

## 4. Recommendation

Use **p = 25.4mm (1")**, grooves 2.0 wide and 1.0 deep, dots sunk 0.6, no raised border.

- It fits both tile sizes exactly (6 × 6 and 3 × 6) and continues across joints in any direction, whether tiles are on supports or on the table.
- With the half-pitch phase, every octagon centre sits on a 1" grid square centre. The paving then doubles as a movement and measuring grid that lines up with supports, slots (3" pitch) and facades.
- A 25mm base sits on one 23.4mm octagon. That reads clearly at 28–32mm scale, and the sunk dots give an obvious place for jade accents (decision 11).
- The alternatives each have a use: 38.1 for big flagstones (same scale as today's slabs), 19.05 for a finer texture with no grid.

## 5. Open questions for Brian

1. Should octagon paving **replace** the 4×4 slabs, or should the tile offer a `paving` choice (slabs or octagon) with several pitches?
2. Is dropping the **raised border** acceptable, so the pattern runs edge to edge?
3. Dots: **sunk 0.6** (as prototyped, good for a jade wash), flush, or raised?
4. Grooves: is 2.0 wide × 1.0 deep right for painting and washes, or deeper?
5. Is it acceptable that the joint passes through the dot centres, so each edge dot is split between two tiles?
6. On a test print, check the groove flanks along the tile's long axis, which sit at exactly 45° when printed on edge.
