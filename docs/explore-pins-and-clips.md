# Exploration: a pin-only system

Date: 2026-12-22. Status: **exploring a full move from clips to pins** (decision 140). No model has changed.
The pin is the accent pin of decisions 134 to 139 ([PR 108](https://github.com/briansurratt/openscad-hive-theme/pull/108)), to be built and test printed in #109.

This first compared pins with clips, then tried to fit thin facades to parts already printed. Brian then ruled that out: the project is still in preproduction, existing prints don't need saving, and any decision that comes from the clips can be reversed. So this is a clean sheet.

## 1. Summary

- **Pins can replace every clip.** Each facade is pinned at the bottom to the support and at the top to the walkway tile.
- **Facades go from 15mm to 8mm deep.** The plain 6" low facade uses 26% less plastic at 5% infill and 33% less at 15%.
- **Supports gain even more.** Low supports use about half the plastic, tall ones about a third less.
- **A whole 6" block uses 20 to 25% less.** The walkway tile barely changes and becomes the largest part of a low block.
- **The pin itself is the risk.** It has never been printed, and its reference shape may be too stiff for PLA (section 6). Test it before changing any other part.

## 2. Why pins need less space

![Clip slot and pin hole to scale](images/explore-pins-and-clips/space.png)

| With 1.6mm of plastic around it | Clip slot | Pin hole |
|---|---|---|
| Across the joint | 17.2mm | 7.4mm |
| Into the part | 12.0mm | 5.5mm |
| Height | 7.4mm | 7.4mm |

So pins save depth and width, but not height. The hole is the reference pin plus `FIT_CLEARANCE` on each side: 4.17mm across and 3.9mm deep.

## 3. The proposed system

![Pin-only blocks, pulled apart](images/explore-pins-and-clips/block.png)

![Sections with clips and with pins](images/explore-pins-and-clips/section.png)

- **One hole spacing everywhere:** first hole 0.75" from the end of a piece, then every 1.5". Every 3" of length gets two holes, so 3" and 6" pieces line up at any 1.5" step. 1.5" pieces such as the covers (#41) fit too. On `fluted` facades the holes fall behind ribs, where the plastic is thickest.
- **Two rows:** 4mm above the table in the support, and the middle of the tile's edge (32.4mm up on low facades, 83.2mm on tall ones). This is as far apart as the joints can get.
- **Not every hole needs a pin.** A 6" facade has eight on its back. Four, two at the bottom and two at the top, are a sensible start.
- **Facade ends** have four pin holes. Neighbours use any of them. At an outside corner the post takes the first and third from one facade and the second and fourth from the other, so each facade gets two pins instead of one clip.
- **Supports** have members 8mm deep, 11mm corner posts, an 8mm high ring and a 12.7mm wide post in the middle of each 6" side. Tall ones add pointed arches. Nothing pushes into the top rail any more, so it can be slim.
- **The corner pegs that locate the tile stay.** They have nothing to do with the clips. The new supports are drawn without them.
- **A riser gets the same edge holes as a tile,** so facades on stacked levels (#32) and the riser facade (#75) attach the same way.

![Supports today and pin-only](images/explore-pins-and-clips/supports.png)

### Small pieces

![Clips and pins on small square pieces](images/explore-pins-and-clips/pieces.png)

A square piece needs to be 33.7mm wide for clips on all four faces at one height, but only 14.3mm for pins.

## 4. What it saves

Estimated grams per part, today and pin-only:

| Part | 5% infill | 15% infill |
|---|---|---|
| Low facade, 6" | 23 to 17 (-26%) | 32 to 22 (-33%) |
| Low facade, 3" | 13 to 9 (-29%) | 17 to 11 (-34%) |
| Tall facade, 6" | 47 to 36 (-22%) | 68 to 47 (-32%) |
| Tall facade, 3" | 25 to 19 (-25%) | 35 to 24 (-32%) |
| Low support, 6x6 | 48 to 26 (-46%) | 62 to 30 (-51%) |
| Low support, 3x6 | 37 to 20 (-46%) | 47 to 22 (-52%) |
| Low support, 3x3 | 25 to 13 (-48%) | 33 to 15 (-55%) |
| Tall support, 6x6 | 98 to 71 (-28%) | 127 to 85 (-33%) |
| Tall support, 3x6 | 77 to 52 (-32%) | 99 to 63 (-36%) |
| Tall support, 3x3 | 55 to 34 (-38%) | 72 to 41 (-43%) |
| Tile, 6x6 | 73 to 72 (-2%) | 107 to 106 (-1%) |
| **Low 6x6 block, tile and 4 facades** | 214 to 166 (-22%) | 297 to 223 (-25%) |
| **Tall 6x6 block, tile and 4 facades** | 358 to 287 (-20%) | 507 to 378 (-25%) |

- If time follows plastic, the hour-long low facade becomes about 45 minutes. Slice a test part to confirm.
- Savings are smaller at low infill, because the outer walls make up most of the part and barely shrink.
- The lighter supports are partly the #79 idea of 8mm members. Brian went back to 12.7mm (decision 133), for a top edge that stays stiff when a clip is pushed in. With pins that reason goes away, but a support this light still needs a test print.

### Going further

| Option | Low 6" facade or 6x6 tile | Cost |
|---|---|---|
| 6mm facades | 15 g at 5% (-33%), 18 g at 15% (-42%) | No end holes, so no facade-to-facade joint and no corner post as designed |
| 10mm tile instead of 14mm | 64 g at 5% (-13%), 87 g at 15% (-19%) | Walkways, facades and riser drop 4mm; more likely to wobble when printed on edge |

The 14mm tile comes from the reference system, not from the clips. An edge pin and the paving grooves need about 8.4mm.

## 5. Decisions this would change

| Decision | Today | Pin-only |
|---|---|---|
| 29 | Push-fit clip for every joint | Snap pin for every joint |
| 32, 64 | 15mm facade body, never thinner at the joint edges | 8mm |
| 34, 40 | Joints every 3" | Joints every 1.5", first at 0.75" |
| 36 | One row on low supports | Two rows on every facade: support ring and tile edge |
| 35, 131 to 133 | 12.7mm members, posts beside the clips | 8mm members, middle posts and arches |
| 55 | No joints on the riser | Pin holes in its edge |
| 62, 63, 100 | Two end slots per facade end; one clip per facade at a corner post | Four end holes; two pins per facade |
| 77 | 12.5mm straight ends on curved facades, for the end clip | About 5.5mm |
| 138 | Pins on accent parts only | Pins everywhere |

Not affected: the grid and heights, the pegs, the paving, upright facade printing and the 45° rule. The relief of `ridged_texture` and `spiked` can stay the same on a thinner body. `fluted` needs a new section, because its flutes and taper were fitted around the 15mm body.

## 6. Risks

- **The bumps look too high for PLA.** With 0.2mm clearance and 0.5mm bumps, each prong bends 0.3mm. A simple beam estimate gives about 12% strain, and PLA usually breaks at a few percent. The estimate is pessimistic for such short prongs, but the gap is large. Bumps of 0.25 to 0.4mm, or a longer pin, may be needed. A longer pin needs deeper holes, which would add to the facade depth.
- **Strength.** A pin has 10mm² of plastic at the joint and a clip 52mm². Four pins on a 6" low facade give about 40% of the two clips it has today, but they hold it at both top and bottom.
- **Small loose parts.** Four pins per 6" facade is 16 for a 6" block, each 7mm long. They print in batches and weigh about 0.06 g each.
- **Taking blocks apart.** The facades hold the tile, so they come off before the tile lifts.
- **Thin upright prints.** An 8mm deep, 90mm tall facade is more likely to wobble than a 15mm one. It may need a brim.

**Hole direction:** put the hole's flat on top, as the part stands in use. Two parts then always match, however a tile or support is turned. On parts printed upright, the flat is a bridge under 3mm wide and the curve below it stays at about 45°. Holes that face up or down need their own rule.

## 7. Suggested order

1. **Pin test.** Pins and small hole blocks with several bump heights (#109). This is cheap and decides everything else.
2. **One low 3" set:** 3x3 support, 3x3 tile and a plain 3" facade, all pin-only.
3. **Tall 3" set,** to check the arches and thin upright facades.
4. **The remaining sizes,** then the patterns and corners.

Until step 1 passes, it makes sense to hold `ridged_texture` (#18), `spiked` (#19), the corners (#86 to #91, #93) and the lighter supports (#102 to #107), because their depths would change.

## 8. How the numbers were made

`tools/estimate_pin_system.py` holds the proposed dimensions, estimates the filament and draws the 3D views. `tools/compare_pins_clips.py` compares the joints, and `tools/sketch_pins_clips.py` draws the flat figures. The estimates assume two walls, five top and three bottom layers, 0.2mm layers and PLA, and leave out pegs, pins and paving grooves. It isn't a slicer, so trust the percentages more than the grams. The strength figures compare cross-sections only.
