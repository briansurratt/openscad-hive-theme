# Exploration: pins instead of clips, or beside them

Date: 2026-12-22. Status: **waiting for Brian's choice** (decision 140). No model has changed.
The pin is the accent pin of decisions 134 to 139 ([PR 108](https://github.com/briansurratt/openscad-hive-theme/pull/108)), to be built and test printed in #109.

## 1. Summary

- **Recommendation: use both.** Clips keep joining supports, tiles and facades. Pins join anything too small for a clip.
- **Pins save depth, not height.** A plain facade could go from 15mm to 8mm deep and use about a third less filament. Tiles, supports and overall heights stay the same.
- **Pins fit where clips can't.** A piece needs to be about 34mm square to take a clip on all four faces, but only about 15mm for pins.
- **Pins only would mean reprinting every support and tile**, for joints that are weaker and not yet test printed.
- **An adapter, half clip and half pin**, would let small new pieces attach to the slots on parts that are already printed.

## 2. Space each joint needs

![Clip slot and pin hole to scale](images/explore-pins-and-clips/space.png)

| With 1.6mm of plastic around it | Clip slot | Pin hole | Saving |
|---|---|---|---|
| Across the joint | 17.2mm | 7.4mm | 9.8mm |
| Into the part | 12.0mm | 5.5mm | 6.5mm |
| Height | 7.4mm | 7.4mm | none |

The pin hole here is 4.17mm across and 3.9mm deep: the reference pin plus `FIT_CLEARANCE` on each side. A lead-in chamfer would take slightly more room at the mouth.

## 3. Pins instead of clips

![Facade depth with clips and with pins](images/explore-pins-and-clips/section.png)

| Part | What sets its size today | With pins only |
|---|---|---|
| Plain facade | 10.4mm slot in the back | 15mm down to 8mm deep |
| 6" rampart with a facade on both sides | Two facade bodies | 182.4mm down to 168.4mm deep |
| Corner post (#93) | 15mm facade body | Follows the facade, so 8mm |
| Walkway tile | 14mm walkway height | No change |
| Lighter supports (#79) | 12.7mm members chosen for stiffness (decision 133); 8.7mm ring set by slot height | No change |
| Riser | No clips (decision 55) | No change |

Estimated filament for a plain facade:

| Facade | Today, 15mm | Clips, 12.6mm | Pins, 8mm |
|---|---|---|---|
| Tall 6" | 68 g | 61 g (-10%) | 47 g (-31%) |
| Tall 3" | 35 g | 32 g (-11%) | 24 g (-32%) |
| Low 6" | 32 g | 29 g (-11%) | 21 g (-33%) |
| Low 3" | 17 g | 15 g (-11%) | 11 g (-34%) |

- **Some of this saving needs no pins.** The slot only needs 12.0mm, so a 12.6mm facade body would work with today's clips.
- The table is for `plain`. Relief adds to the depth, and `fluted`, `ridged_texture` and `spiked` were all drawn on a 15mm body, so they would need new sections.
- An 8mm deep, 90mm tall facade is also more likely to wobble or come loose while printing upright.

### What it costs

- **Compatibility.** Clip parts and pin parts don't join. All the supports are printed and confirmed (decision 130) and would be printed again.
- **Strength.** At the joint, a clip has 52mm² of plastic and a pin 10mm², so it takes about five pins to match one clip in shear.
- **More loose parts.** A clip is 14mm wide and resists twisting. A single pin resists it only through its flat, so each clip becomes at least two pins, each 7mm long.
- **It is unproven.** The clip joints passed Brian's mixed and staggered tall runs. Our own pin hasn't been built or printed yet.

## 4. More connections on small pieces

![Clips and pins on small square pieces](images/explore-pins-and-clips/pieces.png)

| Smallest square piece with joints at one height | Clips | Pins |
|---|---|---|
| On two opposite faces | 22.5mm | 9.4mm |
| On all four faces | 33.7mm | 14.3mm |

Where that helps in the open issues:

| Piece | With clips | With pins |
|---|---|---|
| 15mm corner post (#93) | The two pockets cross, so each facade gets one clip, at alternating heights | Holes fit at the same height, so each facade can have two or more |
| Facade for the 14mm riser (#75) | An end slot doesn't fit: it needs 17.2mm and the strip is about 14mm high and 15mm deep | An end hole fits |
| 1.5" covers (#41) | One clip per side fits | Several pins across a side, or a pin straight down into the tile |
| Spires and other details (#48) | Needs a 17.2 × 7.4mm face, 12mm deep | Needs a 7.4mm square face, 5.5mm deep |
| Bowl, plinth and accent tiles (#39) | n/a | Already decided (134 to 139) |

A pin also leaves a smaller hole when nothing is attached: 4.2mm across, against 14 × 4.2mm for a slot.

## 5. Pins beside clips

![Adapter and shared facade ends](images/explore-pins-and-clips/combine.png)

The pins are simplified in the drawing: no dimples or rounding.

1. **By size.** Clips for supports, tiles and facades. Pins for pieces under about 1.5", and for anything that attaches from above or to a facade's front.
2. **Adapter.** Half of today's clip with two pin ends, 8mm apart so the piece can't twist. It prints flat in one piece. The new piece needs to be 15.4mm wide and 5.5mm deep, and it can use any clip slot that is free.
3. **Both on one joint.** Tall facade ends have room for pins between the clips. Low facade ends don't: there is 5.4mm between the clips and a pin needs 7.4mm. The clips already line these joints up, so there is little reason to add pins there.

## 6. Design notes for #109

- **Always put the hole's flat on top, as the part stands in use.** Two parts then always match, even when a tile or support is turned. On parts printed upright the hole also needs no support: the flat is a bridge under 3mm wide and the curve below it stays at about 45°. Holes that face up or down, like the accent tile's, need their own rule for which way the flat points.
- **The 0.5mm bumps look too high for PLA.** With 0.2mm clearance each prong has to bend 0.3mm. A simple beam estimate gives about 12% strain, and PLA usually breaks at a few percent. The estimate is pessimistic for such short prongs, but the gap is large. A test coupon could try bumps of 0.25, 0.3, 0.4 and 0.5mm. Small bumps are near what the printer can resolve, so a longer pin may be the better answer.

## 7. Suggested next steps

1. Print the #109 coupon, with several bump heights. Everything else depends on it.
2. If the pin holds, build the adapter and test it in a printed support.
3. Use pins on the corner post (#93) and the riser facade (#75) when those are built.

## 8. How the numbers were made

`tools/compare_pins_clips.py` works from `core/standard.scad` and the pin's measurements. The filament estimate assumes two walls, 15% infill, five top and three bottom layers, 0.2mm layers and PLA. It isn't a slicer, so trust the percentages more than the grams. The strength figures compare cross-sections only. `tools/sketch_pins_clips.py` draws the figures.
