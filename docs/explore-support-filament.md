# Exploration: supports that use less filament

Issue: #79. Date: 2026-12-22.
Status: **design confirmed by Brian, nothing built yet.** Brian chose posts beside the clips (decision 131), middle posts on the low 6" runs (132) and 12.7mm deep members (133). Section 6 has the final form; sections 4 and 5 record the options as they were compared. No support model has changed.

## 1. Summary

- The final design saves about 22% of the filament in the tall supports and 32 to 39% in the low ones (section 6), with every clip slot, peg and socket exactly where it is now.
- Going from 15% to 8% infill would save about 16% on today's parts with no redesign, and it stacks with any idea here.
- The main risk is stiffness when a clip is pushed into a top slot. Only a test print can settle it.

## 2. Where the filament goes today

Estimate for `support_tall_full`, 127 g:

| Part of the print | Grams |
|---|---|
| Walls (2 loops) | 66 |
| Infill (15%) | 43 |
| Solid top and bottom layers | 19 |

Three things stand out in the shape:

1. **The braces hold nothing up.** They run from the bottom centre to the corner posts, which are already supported. The solid gussets are what carry the top pieces.
2. **The full 12.7mm depth is only needed at the clip slots** (10.43mm deep plus a back wall) and at the corner posts (peg and socket).
3. **Low supports are nearly solid walls.** The top pieces sit directly on the ring, although the tile is located by the corner posts and the low slots are all in the ring.

## 3. What must not change

The printed supports fit their tiles, clips, facades and risers (decisions 103 and 130), so every idea keeps:

- footprint, height, pegs and bottom sockets;
- both slot rows, their positions, and at least 1.6mm of plastic around each slot;
- printing without supports, with faces no more than 45° from vertical.

## 4. Ideas

![Side views of today's supports and ideas A to C](images/explore-support-filament/side-views.png)

- **A. No braces.** Delete the braces and change nothing else. Does nothing for the low supports.
- **B. Legs under the clips.** The ring drops to 8.7mm, just enough to cover the slots. On 6" sides a 6mm leg from the bottom centre carries each top clip pad, replacing the brace and most of the gusset. On 3" sides the top is a pointed arch. Low supports become a ring with four posts.
- **C. B, with 8mm members.** Same as B, but everything except the clip pads and corner posts is 8mm deep instead of 12.7mm.

B and C look the same from the side, because they differ only in how far the members reach in from the outer face:

![Ideas B and C in 3D and from above, with the plastic C removes in orange](images/explore-support-filament/depth-views.png)

Estimated grams per part at 15% infill, with C as first drawn (diagonal legs, no middle posts). Section 6 has the numbers for the chosen design:

| Support | Today | A | B | C | C at 8% infill |
|---|---|---|---|---|---|
| Tall 6x6 | 127 | 106 (-16%) | 96 (-25%) | 82 (-35%) | 74 |
| Tall 3x6 | 99 | 84 (-15%) | 76 (-24%) | 66 (-33%) | 59 |
| Tall 3x3 | 72 | 62 (-14%) | 55 (-22%) | 51 (-29%) | 45 |
| Low 6x6 | 62 | 62 (0%) | 37 (-39%) | 33 (-47%) | 30 |
| Low 3x6 | 47 | 47 (0%) | 29 (-39%) | 25 (-46%) | 23 |
| Low 3x3 | 33 | 33 (0%) | 20 (-39%) | 18 (-44%) | 17 |

### Diagonal legs or straight posts?

Brian asked why the legs lean at all (2026-12-22). They don't need to.

![Diagonal legs, posts under the clips and posts beside the clips](images/explore-support-filament/legs-or-posts.png)

| Tall 6x6, 8mm members | Grams | Notes |
|---|---|---|
| Diagonal legs | 82 | Resist sideways lean (racking) in the plane of the side, but the corner posts and gussets already do that; long and thin, and they print leaning |
| Posts under the clips | 80 | Lightest, but each post stands on the 1.6mm roof of the lower slot |
| Posts beside the clips | 85 | Shorter, solid from the tile to the table and clear of the slot; a pointed arch carries the clip pad, like the 3" sides |

**Posts beside the clips** is the chosen version: about 3 g more than the diagonals, for a straight load path. This is reasoning from the shapes, not a strength calculation.

### Trade-offs

| Idea | For | Against |
|---|---|---|
| A | Smallest change | Least saving; the frame loses its cross-bracing |
| B | Top clip pads are carried straight down to the table | Thin 6mm legs or posts could be knocked; the low tile rests on four posts instead of long top pieces |
| C | Biggest saving | As B, and the top rail is only about a sixth as stiff against an inward push (8.7 × 8³ against 12.7⁴, solid sections) |

### Looked at and not recommended

- **Thin closed walls** (1.6mm panels between the posts, idea D in the script). They contain less than half the plastic volume of today's tall 6x6 but save only 7% of its filament, because a thin wall prints solid. Making parts thinner stops helping once the walls meet; fewer and shorter members help more.
- **Four loose corner legs with no ring.** Little left to save beyond C, and nothing holds the legs square.
- **Fewer clip slots.** It would break mixed and staggered runs (decision 40).

The riser is the same 12.7mm ring and could be slimmed the same way later.

## 5. How the numbers were made

`tools/estimate_support_filament.py` samples each shape on a 0.145mm grid and splits every 0.2mm layer into two 0.87mm-total walls, 5 solid top layers, 3 solid bottom layers and infill, at 1.24 g/cm³ (PLA). The settings are assumed, not Brian's. Its solid volume for today's tall 6x6 is within 1% of the exported R1 STL. It isn't a slicer, so trust the percentages more than the grams. Pegs, about 0.1 g each, are left out.

The overhang check in the script reports a few mm² on the tall parts of idea C, all along edges where two 45° faces meet. The faces themselves are 45°.

`tools/sketch_support_filament.py` draws the side views from the same shapes, and `tools/sketch_support_depth.py` the 3D and top views.

## 6. The final design

- Every member is 12.7mm deep, as today (decision 133; Brian first chose 8mm, then went back to 12.7mm).
- The bottom ring is 8.7mm high.
- Tall supports: a 6mm wide post beside each clip on 6" sides, with a pointed arch to the corner post; one pointed arch across 3" sides (decision 131).
- Low supports: a ring with corner posts, plus a post of the same size in the middle of every 6" run, without a peg because the tile has no hole there (decision 132).

![All six supports in their final form](images/explore-support-filament/final-supports.png)

| Support | Today | Final | Saving | Final at 8% infill |
|---|---|---|---|---|
| Tall 6x6 | 127 g | 100 g | 22% | 87 g |
| Tall 3x6 | 99 g | 77 g | 22% | 67 g |
| Tall 3x3 | 72 g | 55 g | 22% | 47 g |
| Low 6x6 | 62 g | 42 g | 32% | 38 g |
| Low 3x6 | 47 g | 31 g | 34% | 28 g |
| Low 3x3 | 33 g | 20 g | 39% | 18 g |

## 7. Next steps

Nothing gets built until Brian asks for it. The suggested order is two small steps, each with a test print before any other size changes:

1. **Low 6x6.** Large saving and the least risk, since its slots are all in the ring on the table.
2. **Tall 6x6.** Push clips into the top slots and lean on the tile.

Some current tests describe the old frame (braces on every side, solid 3" low walls, continuous low top bars) and would be rewritten first. The slot, peg and socket tests stay as they are.
