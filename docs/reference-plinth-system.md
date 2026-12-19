# Reference system analysis — Plinth support / City tile / Plinth facade

Source: three STLs and a render supplied by Brian on 2026-12-19, an existing third-party system that implements the target concept. Measured in the workspace with trimesh cross-sections. All numbers are in mm and approximate (±0.1).

## Assembly

```mermaid
flowchart TB
    T[CityTilePlain<br/>walkway tile, 150 × 150 × 14] -- holes over corner pegs --> S
    S[PlinthSupport<br/>structural core, 150 × 150 × 80.4] -- clips, back face --> F
    F[PlinthStraight1<br/>themed facade, 150 × 21.65 × 184] -- clips, end faces --> F2[next facade]
    S -- clips, outer faces --> S2[next support]
    T -- clips, tile edges --> T2[next tile]
```

## PlinthSupport (structural core, unthemed)

| Feature | Measurement |
|---|---|
| Footprint × height | 150 × 150 × 76.4 frame, corner pegs to 80.4 |
| Frame member thickness | 12.66 |
| Bottom ring | z 0 – 11.4, full perimeter |
| Top ring | L-shaped corner pieces at z ~65 – 76.4, legs ~46 long |
| Sides | Open panels with 45° diagonal braces (prints support-free, saves material) |
| Corner pegs | Domes on the top of each corner, ~6 from each edge, ~4 tall |
| Clip slots | On every outer face: 2 per side (centres at 35.6 and 114.4, i.e. 75 ± 39.4), in two rows (z 2.9 – 7.1 and z 69.6 – 73.8) |

## Clip slot profile (same on support, facade and tile)

| Depth from face | Width |
|---|---|
| 0 – 2.0 | 14.0 (mouth) |
| 2.0 – ~5.9 | tapers 13.5 → 10.5 |
| ~5.9 – 10.43 | ~10.0 (straight) |

Height of the slot: 4.2. **No undercut chamber.** These are tapered push-fit pockets, so the clip presses in horizontally and holds by friction. The clip itself isn't in the supplied files; from the render it is a flat, symmetric double-ended key, about 21 long × 14 wide × ~4 thick.

## CityTilePlain (walkway)

| Feature | Measurement |
|---|---|
| Size | 150 × 150 × 14 (supplied STL is stood on edge for printing) |
| Top | Textured stone, 4 × 4 slabs on a 37.5 pitch |
| Underside | Peg holes at the corners (~Ø5, ~6 from each edge) matching the support's domes; recesses 7 deep at the slot positions |
| Edges | Clip slots at mid-thickness, 2 per side, for tile-to-tile joins |
| Walkway surface height | 76.4 (support top) + 14 = **~90.4** above the table |

## PlinthStraight1 (themed facade — the part to recreate in Hive style)

| Feature | Measurement |
|---|---|
| Size | 150 long × 21.65 deep × 184 tall (stands upright) |
| Back face | Flat from z 0 to ~96; sits against the support's outer face |
| Back clip slots | Same x positions and z rows as the support's outer-face slots, so they line up across the joint |
| End clip slots | **Rotated 90°** (slot on edge), near the back face (y ~16.5 – 20.7), at z ~11 – 25 and ~72 – 86. Closed push-fit pockets for facade-to-facade joins. |
| Above the walkway | Balustrade parapet from ~96 to ~120, spires up to 184 |
| Front | All the decoration: base moulding, panelled wall, cornice, balustrade, spires |

## What this changes in our design

- The themed piece is a **facade skin** clipped onto an **unthemed structural core**, not a standalone wall standing on floor tiles.
- Walkways are tiles resting on the core, located by corner pegs (this matches decision 19).
- The facade's end slots are the rotated slots of decision 15. Because the pockets are push-fit with no undercut, the earlier "must open at the bottom" constraint (decision 20) **does not apply**. That constraint came from the 2017 OpenLOCK chamber geometry used in R1.
- A 150 mm module with a walkway at about 90 mm sets the scale of everything.
