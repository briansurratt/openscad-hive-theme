# Exploration: corners and curves

Status: **settled** for corners and single-module curves (decisions 61–79). Concave curves pinned (71); 2x2 sweep post launch (73, #36).
Milestones: v0.4 (R4 corners, issues #86–#91 and #93, decisions 127–128; 6" legs deferred to "v2.0 corners with six inch legs", #94–#99, decision 129) and v0.5 (R5 curves, #23–#25).
Sketches: `docs/images/explore-corners-curves/`, made by `tools/sketch_corners_curves.py` (plan views, to scale, plain facade depth D = 15mm).

## 1. Why now

Printing is slower than coding, and the v0.1 measurements (facade body, end slots, slot pitch, support frame) are still easy to change. Corners and curves are where those measurements are most likely to break, so this doc checks them first.

**Short answer:** nothing in v0.1 has to change for corners. Curves need a few new rules but don't change v0.1 either. One rule would help a lot, and it belongs in v0.3 (sub-patterns), before any relief is designed: keep facade ends plain (§3.3).

## 2. Legend

| Colour | Meaning |
|---|---|
| Grey | Support (unthemed frame) |
| Jade | Standard facade |
| Pale jade | New or changed facade variant |
| Dark jade | Corner post |
| Red | Overlap (a clash) |
| Black | Clip slots. Flat slots in support faces; thin bars are on-edge end slots |

Dashed lines are the 6" module grid, faint lines the 1" grid.

## 3. 90° corners

### 3.1 Finding: corners need no new support

A standard 6" × 6" support already has four faces with slots on every face. An outside corner is just a standard support with facades on two adjacent faces. An inside corner is three standard supports in an L, with facades on the two inner faces. So issues #21 and #22 are **facade** problems. They don't need corner supports.

The problem is only the facade depth D (15mm plus relief) standing outside the support footprint:

- **Outside corner:** a D × D square is left empty at the corner.
- **Inside corner:** two standard facades overlap in a D × D square.

### 3.2 Outside corner options

| O1 corner post | O2 extended end |
|---|---|
| ![O1](images/explore-corners-curves/o1-corner-post.svg) | ![O2](images/explore-corners-curves/o2-extended-end.svg) |
| **O3 mitred ends** | **O4 L-shaped corner facade** |
| ![O3](images/explore-corners-curves/o3-mitre.svg) | ![O4](images/explore-corners-curves/o4-wrap.svg) |

| Option | New parts | Pros | Cons |
|---|---|---|---|
| **O1 corner post** (recommended) | 1 post per height (tall, low), not per sub-pattern | Standard facades unchanged. Uses the existing on-edge end slots on both sides. A post is a natural Hive feature: a rib, buttress or spire can rise from it, like the kit sheet's corner pieces. Any two sub-patterns can meet at a corner. | Small part (D × D × 92). Holds only by two end clips; it isn't clipped to the support. |
| O2 extended end | Left and right "extended" variant of every facade | No extra part | Doubles the facade variants. The seam shows on one face. |
| O3 mitred ends | Mitred variant of every facade (both hands) | Cleanest seam | Slot sits on a 21mm mitre face, diagonal into the body. Both facades must be the same depth. Doubles the variants. |
| O4 L-shaped facade | 1 L per sub-pattern and height, plus half facades | Pattern wraps round the corner, like the kit sheet's L pieces | Forces half facades next to every corner. L parts are large and per pattern. |

### 3.3 Outside corner: chosen design (decision 62)

**Corner post for most corners**, with the L-shaped facade kept for feature corners.

#### Corner post (O1)

| Post close-up | Post faces unfolded |
|---|---|
| ![post detail](images/explore-corners-curves/o1-post-detail.svg) | ![post elevation](images/explore-corners-curves/o1-post-elevation.svg) |

- **Size:** a 15 × 15mm core, `FACADE_H` tall (92.2 tall, 41.4 low). Hive relief (rib, buttress, spire) goes on the two outward faces only, so it never touches a facade.
- **Finding: the end slots cross.** Both facades put their end slots at the same heights, 7.5mm from the back. Inside a 15mm post the two pockets meet in the middle (red square). This doesn't depend on the post size: both pockets lie within 10.43mm of the corner, so a bigger post doesn't help.
- **Fix: one clip per facade, at alternating heights.** Face A takes the facade's bottom end slot, face B takes the top one. Each facade still has its full set of clips into the support, plus one into the post, and the post holds by two clips in two planes, as Brian expected. No change to the facades or to v0.1.
- **No left and right hands:** every outside corner is the same geometry turned, so one post per height fits all four corners of a square rampart.
- **Low height finding:** at 41.4mm, the 0.75" end-slot inset puts the two 14mm-tall end slots 3.3mm apart, so they merge into one pocket. The low facade (issue #10, v0.2) needs its own inset; about 10mm gives two separate slots (3mm below, 7mm between, 3.4mm above). **Decided (decision 63): two slots, about 10mm inset.** This is the one measurement this exploration says to change, and it is a v0.2 part, not v0.1.

#### L-shaped facade (O4), for feature corners

| 3" legs | Full 6" legs (O4b) |
|---|---|
| ![O4](images/explore-corners-curves/o4-wrap.svg) | ![O4b](images/explore-corners-curves/o4b-wrap-full.svg) |

- **3" legs:** each leg covers half a support face, so it lines up with only one support slot column (the slot 1.5" from the corner). That is one clip per leg on the low height and two (one column, two rows) on the tall height. This is the weakness Brian pointed out, and it forces half facades beside the corner.
- **Full 6" legs (O4b):** each leg covers a whole support face, so it gets both slot columns, the same as a standard facade. It replaces both facades on the corner support plus the corner itself, and its leg ends join standard facades with normal end slots. The pattern wraps the corner with no seam, and nothing crosses, because the corner is solid.
- **Size:** about 167 × 167mm in plan and 92mm tall, printed upright. That fits a 250mm-class bed.
- **Cost:** one L per sub-pattern and height, so keep it for sub-patterns where a wrapped corner matters (a buttressed tower corner, for example).

**Decision 67:** make the outside L in both versions, full 6" legs and 3" legs, the same as the inside L (decision 66).

#### Corner parts summary

| Part | Per | Legs | Clips into the support |
|---|---|---|---|
| Corner post | height | n/a | none; one end clip from each facade |
| Outside L | sub-pattern and height | 6" or 3" | 2 columns per leg (6"), 1 column (3") |
| Inside L | sub-pattern and height | 6" or 3" | 2 columns per leg (6"), 1 column (3") |

No corner supports. 3" legs are followed by half facades.

### 3.4 The plain end zone (decided per sub-pattern, decision 64)

**Decision 64:** handled per sub-pattern in v0.3, with one hard rule: a facade's joint edges are never thinner than the 15mm body. The analysis below is kept as input for each sub-pattern.
 (proposed rule for v0.3)

Every corner option assumes facade ends are the plain 15mm body. If a sub-pattern's relief runs right to the end, then a corner post has to grow to the deepest relief, and an inside corner (below) clashes with relief.

Proposed rule: **relief stops a fixed distance short of each facade end** (the "end zone"), so every end is the 15mm body, the same depth for all sub-patterns. Then:

- one corner post per height fits every sub-pattern;
- inside corners always meet a flat 15mm face;
- facade-to-facade end joins line up even between different sub-patterns.

The end-zone length is a question (Q2). A guide: at least D, so a shortened inside facade never touches relief.

### 3.5 Inside corner options

| The problem | I1 shortened facade |
|---|---|
| ![clash](images/explore-corners-curves/i0-clash.svg) | ![I1](images/explore-corners-curves/i1-shortened.svg) |
| **I2 mitred ends** | **I3 inside L facade** |
| ![I2](images/explore-corners-curves/i2-mitre.svg) | ![I3](images/explore-corners-curves/i3-wrap.svg) |

| Option | New parts | Pros | Cons |
|---|---|---|---|
| **I1 shortened facade** (recommended) | One variant per pattern and height: 6" − 15mm, plain end butts against the other facade's end zone | Back slots still line up (they are measured from the support). One extra variant. | Inside seam has no clip. Both facades are still clipped to their supports, so it may not need one. |
| I2 mitred ends | Mitred inside variant of every facade (both hands) | Cleanest seam | Same costs as O3. |
| I3 inside L facade | 1 L per pattern and height, plus half facades | Pattern wraps | Same costs as O4. |

#### Chosen: inside L facade (decision 65)

![I3b](images/explore-corners-curves/i3b-wrap-full.svg)

Brian chose the inside L: one custom piece instead of two, the simplest to use, and probably the easiest to theme, at the cost of a bigger print. Proposed: **full 6" legs** (I3b), like the outside L (O4b). Each leg covers a whole inner support face, so it gets both slot columns, and no half facades are needed beside the corner. The leg ends join standard facades with normal end slots. About 152 × 152mm in plan, 92mm tall, printed upright: fits a 250mm-class bed. One per sub-pattern and height.

**Decision 66:** also make the inside L with **3" legs** (I3 above), for more layout options. A 3" leg lines up with one support slot column and is followed by a half facade.

With the end zone rule, I1 is a parameter on the existing facade module (`end_trim = FACADE_BODY` at one end), not new geometry.

## 4. Curves

### 4.1 Two curve families

The design doc says "curves on 6" radii". That can mean two different pieces:

| C1 round outside corner | C2 sweep |
|---|---|
| ![C1](images/explore-corners-curves/c1-round-corner.svg) | ![C2](images/explore-corners-curves/c2-sweep.svg) |

| | C1 round corner | C2 sweep |
|---|---|---|
| Shape | Quarter disc, r = 6" | Band from r = 6" to 12" (walkway stays 6" wide) |
| Footprint | 1 module, replaces a square outside corner | 2 × 2 modules (the inner 1 × 1 is open ground) |
| Ends | Two radial 6" faces, standard slots at 1.5" and 4.5" | Same |
| Facade | Convex only | Convex on the outside; concave on the inside is possible |
| Inside of the turn | Sharp inside corner (use I1) | Curved (concave facade) or bare |
| Prints in one piece? | Yes (facade chord 237mm, see 4.2) | No, split into segments |

**Decision 73:** the sweep (C2) is deferred to the Post launch milestone (issue #36); v0.5 builds the round corner (C1).

Both families keep their ends on the module grid, so straight runs connect at both ends with standard slots, and the paving stays in phase (4.4).

### 4.1a Concave curves without the sweep: the fillet (C3)

![C3](images/explore-corners-curves/c3-concave-fillet.svg)

The round corner (C1) has no concave face: its inside is a sharp corner. A concave face needs a support whose edge curves inward. Besides the sweep, there's a one-module way to get one: a **fillet** that fills an inside corner cell and rounds it off. The cell is a square minus a quarter disc centred on its far corner.

- At a 6" arc radius the arc meets the cell edges tangentially, so the support, tile and facade all run out to knife-edge tips that can't be printed (red dashed arc).
- A smaller radius, such as 4.5", leaves 1.5" straight flats at each end, where standard slots and pegs can go, and the facade ends square.
- It replaces the inside L at a corner where a rounded courtyard is wanted.
- **Decision 71:** inside round corners are definitely needed; pinned for now.

### 4.1b 3" round corner and 180° end cap (decision 74)

Brian asked for two more curves: a corner rounded at 3" radius, and a 180° arc spanning a whole 6" run end. **Decision 76:** both are built from a **3" × 3" quarter-disc support** (C1 scaled down to 3"), with a matching quarter-disc tile, and a shared 90° arc facade.

| C4 3" round corner | C5 180° end cap |
|---|---|
| ![C4](images/explore-corners-curves/c4-round-corner-3in.svg) | ![C5](images/explore-corners-curves/c5-end-cap.svg) |

**Decision 75:** both go in v0.5, before the 6" round corner (issues #37, #38).

**Decision 77: straight ends before the curve.** Each arc facade runs straight for **12.5mm** at both ends before it starts to curve, so the on-edge end slot (10.43 deep) sits entirely in a straight section and the neighbouring facade's clip goes in square. The support follows: a 3" × 3" square whose outer corner is rounded at r = 76.2 − 12.5 = **63.7mm**, with 12.5mm flats where the facade tails sit. It still fills a 3" × 3" footprint, so neighbouring half facades stay standard. (The sketches show this; the tables below say "quarter disc" for the 3" rounded square.)

With the quarter disc as the building block, **the 180° cap is exactly 2× the 90° corner**: two quarter discs share a centre and make a semicircle, and two arc facades join end to end with the standard on-edge end slots.

| Part | C4 round corner | C5 end cap |
|---|---|---|
| Support | 3" quarter disc + **3" × 3" square** + standard half | 2 × 3" quarter disc |
| Tile | Quarter-disc tile + 3" square tile + half tile | 2 × quarter-disc tile |
| Facade | 1 arc facade + a standard half facade on each 3" flat | 2 arc facades |
| Arc slots | One column at 45° (as decision 72) | One per arc, at 45° and 135° |

New parts: the 3" quarter-disc support and tile, a **3" × 3" square support and tile** (a new size, needed to fill out the 6" corner module), and one 90° arc facade (r = 3") per sub-pattern and height. The quarter disc's radial faces are 3" long, with one standard slot at 1.5", so it clips to the square, a half, or another quarter disc. The corner's 3" flats take standard half facades, with their slots on the existing grid.

**Challenges at 3" radius:**

- **Clip on a tight arc (the 45° slot):** across a 14mm slot mouth an r = 63.7 arc bows about 0.38mm. Probably fine, but worth a print coupon. Fallback: shave a matching flat patch (about 16mm wide) into the support's curve and the facade's back at that slot, so the standard clip seats flush. No custom clip either way.
- **End slots:** no longer a concern, thanks to the 12.5mm straight tails (decision 77).
- **Pegs on the quarter disc:** at its square corner (the arc centre) and at the two arc ends, 6.6mm in from the faces, as usual. There's no peg in the middle of the arc.
- **Frame:** a flat 45° brace can't follow a curve. The arc becomes a solid curved wall section, or curved top and bottom rings with a post at the 45° slot. The 3" square is small enough for a plain ring frame.
- **Facade relief on a tight convex curve:** flutes and ribs spread apart towards the front. That's a per-sub-pattern detail (decision 64).
- **Printing:** all parts are small and convex; tiles stand on a straight edge, facades upright. No segmenting.
- **No corner post needed:** a rounded corner has no gap.

### 4.2 Printer bed and segmenting

Chord and depth (sagitta) of the outer arc, in mm:

| Piece | 90° | 45° | 30° |
|---|---|---|---|
| C1 facade (r ≈ 167) | 237 × 49 | 128 × 13 | 87 × 6 |
| C2 tile (r = 305) | 431 × 89 | 233 × 23 | 158 × 10 |
| C2 facade (r ≈ 320) | 452 × 94 | 245 × 24 | 166 × 11 |

**Decision 69:** Brian's bed is 256 × 256mm or larger, so C1 prints whole and C2 uses 45° segments.

- C1 fits a 250mm-class bed as one 90° piece.
- C2 needs 45° segments on a 256mm bed (Bambu class), or 30° segments on a 220mm bed.
- Tiles print on edge (decision 38). A segment stands on one radial end. Up to 45° the other end leans at most 45°, so it stays within the overhang rule. A 45° C2 tile stands 216mm tall that way. A C1 quarter disc on edge is fine too (it is convex).

### 4.3 Slots on curves

- **Radial ends:** flat faces, standard slots at 1.5" and 4.5" from the inner edge. They match straight pieces and each other.
- **Arc faces (facade to support):** slots cut radially into the arc. Across a 14mm slot mouth the arc bows only 0.08mm at r = 305 and 0.16mm at r = 152, so the standard clip works unchanged.
- **Where on the arc:** **decided for C1 (decision 72): one slot column at 45°**, the middle of the arc. That gives two clips on the tall height (one per row) and one on the low height, and the curved facade is also held at both ends by end clips to the straight facades. The sweep's rule is still open; one column in the middle of each segment would follow the same idea.
- **Facade segment ends:** radial faces with the standard on-edge end slots. A straight 10.43mm slot in a curved end drifts outward by L²/2R: 0.34mm on the 6" corner, leaving 5.1mm of wall in front (5.4 nominal), so the 6" corner needs no straight tails (decision 78). The 3" pieces have them anyway (decision 77): without them the wall would be 4.8mm.

### 4.4 Paving on curves

![paving](images/explore-corners-curves/paving-on-curve.svg)

**Decided (decision 70): world-aligned octagons, clipped to the curved tile, no arc border.** The curve centre sits on a module corner, which is also a dot centre, so the pattern on a curved tile continues straight on from every neighbouring straight tile and across segment joins. No new paving code beyond a clip.

The alternative, octagons bent to follow the arc (polar), looks more "designed" but distorts the stones, needs new code, and breaks phase where it meets straight tiles.

Open detail: slivers of octagon thinner than `MIN_FEATURE` along the arc edge. Simple fix: run a groove (or a plain band about 2mm) along the arc edge.

### 4.5 Curved supports

Open frames like the straight supports: bottom ring and top pieces follow the arc, posts at the segment corners, braces on the radial ends only. Pegs at the corners, `PEG_INSET` from both faces as now. Nothing here changes `FRAME_T` or the peg standard.

## 5. Impact on v0.1 measurements

| v0.1 measurement | Corners | Curves |
|---|---|---|
| `FACADE_BODY` 15 | Unchanged; becomes the end-zone depth | Unchanged |
| End slots centred in the 15mm depth, 0.75" from bottom and top | Tall: used as is (post takes one per facade). Low: the 0.75" inset makes the two slots overlap at 41.4mm, so the low facade needs about 10mm (v0.2, #10) | Used as is on radial ends |
| `SLOT_FIRST` 1.5", `SLOT_PITCH` 3" | Unchanged | Radial ends unchanged; arcs need their own rule |
| Facade length = module | Unchanged (O1); plus one shortened variant (I1) | n/a |
| Support frame, pegs | Unchanged, no corner supports | New curved frames, same standards |
| Tile edge slots | Unchanged | Radial ends unchanged |

Nothing measured in v0.1 needs to change. Before v0.2's low facades, the end-slot inset needs a low-height value. Before v0.3, add the plain end zone rule.

## 6. Questions (asked one at a time)

```mermaid
flowchart TD
    Q1[Q1 Outside corner approach<br/>decided: O1 post, O4b for feature corners] --> Q1b[Q1b Low facade end-slot inset<br/>decided: two slots, about 10mm]
    Q1b --> Q2[Q2 Plain end zone on facades<br/>decided: per sub-pattern, ends never under 15mm]
    Q2 --> Q3[Q3 Inside corner approach<br/>decided: inside L, 6-inch and 3-inch legs]
    Q3 --> Q4[Q4 Which curve family first<br/>decided: C1 round corner]
    Q4 --> Q5[Q5 Printer bed size<br/>decided: 256mm, 45-degree sweep segments]
    Q5 --> Q6[Q6 Paving on curves<br/>decided: straight grid, clipped]
    Q6 --> Q7[Q7 Concave facades in scope?<br/>decided: needed, pinned for later]
    Q7 --> Q8[Q8 Slot positions on arcs<br/>decided for C1: one column at 45 degrees]
```

Answers go in `decision-log.md` from decision 62.

## 7. Cheap print checks before full parts

Once the answers settle, two small coupons could check the risky bits without printing whole pieces:

- **Corner coupon:** a low-height corner post with the two facade-end stubs, to check the on-edge end clips hold a post.
- **Arc slot coupon:** a short C1 arc stub of support plus facade, to check a clip in a slot cut into a curved face.
