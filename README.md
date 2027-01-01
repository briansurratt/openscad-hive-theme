# Hive Ramparts

Parametric OpenSCAD terrain for **exterior** 28–32mm tabletop play, in the style of the jade Hive ramparts. Unthemed **supports** carry **walkway tiles**, and themed **facades** clip onto the front. The structure follows a reference plinth system as a pattern only; it is not interchangeable with it. Everything prints on FDM in PLA without supports.

- Design: [docs/design.md](docs/design.md) (design v2)
- Reference measurements: [docs/reference-plinth-system.md](docs/reference-plinth-system.md)
- Decisions: [decision-log.md](decision-log.md)
- Contributing (issue workflow, required renders): [CONTRIBUTING.md](CONTRIBUTING.md)
- Testing strategy: [docs/testing-strategy.md](docs/testing-strategy.md)

## Release 1 (design v2): fit test and tall walking skeleton

| Part | Print size (mm) | Volume | Notes |
|---|---|---|---|
| `clip` | 13.6 × 20.46 × 3.8 | 0.9 cm³ | Prints flat; fits every slot, flat or on edge |
| `fit_test` | 103 × 12.5 × 24 | 9.6 cm³ | 2 flat-slot coupons, 2 on-edge-slot coupons, peg and hole coupons |
| `support_tall_full` | 152.4 × 152.4 × 80.2 | 296 cm³ | 3" open frame, 45° braces, 4 corner pegs, 16 slots (2 rows × 2 per side) |
| `support_tall_half` | 76.2 × 152.4 × 80.2 | — | Half-length frame (decision 92), 4 corner pegs, 12 slots (2 rows: 1 front, 1 back, 2 per side) |
| `support_low_full` | 152.4 × 152.4 × 29.4 | — | 1" ring frame, no braces (decision 94), 4 corner pegs, 8 slots (1 row × 2 per side, decision 36) |
| `support_low_half` | 76.2 × 152.4 × 29.4 | — | Half-length 1" ring frame (decision 96), 4 corner pegs, 6 slots (1 row: 1 front, 1 back, 2 per side) |
| `support_tall_3x3` | 76.2 × 76.2 × 80.2 | — | Square 3" frame (decision 97), braced on all sides, 4 corner pegs + bottom sockets, 8 slots (2 rows × 1 per side) |
| `support_low_3x3` | 76.2 × 76.2 × 29.4 | — | Square 1" ring frame (decision 98), solid 3" walls on all sides, 4 corner pegs + bottom sockets, 4 slots (1 row × 1 per side) |
| `tile_full` | 152.4 × 14 × 152.4 | 315 cm³ | Printed on edge; octagon-and-dot paving at 0.5" (12 × 12), 8 edge slots, 4 peg holes |
| `tile_half` | 76.2 × 14 × 152.4 | 156 cm³ | Printed on edge; octagon-and-dot paving (6 × 12), 6 edge slots, 4 peg holes |
| `facade_tall_full_plain` | 152.4 × 15 × 90.2 | 207 cm³ | Printed upright; 4 back slots that match the support, 4 on-edge end slots |
| `facade_tall_half_plain` | 76.2 × 15 × 90.2 | ~103 cm³ | Half-length (decision 99), printed upright; 2 back slots (one column at 38.1) that match `support_tall_half` or either column of a full support, 4 on-edge end slots |
| `facade_low_full_plain` | 152.4 × 15 × 39.4 | ~89 cm³ | Low height (issue #10), printed upright; 2 back slots in one row at 5.0 that match `support_low_full`, 4 on-edge end slots at 10 and 29.4 (decision 100) |
| `facade_low_half_plain` | 76.2 × 15 × 39.4 | ~44 cm³ | Low half length, printed upright; 1 back slot at 38.1 that matches `support_low_half` or either column of a full low support, 4 on-edge end slots at 10 and 29.4 |
| `facade_tall_full_fluted` | 152.4 × 21 × 90.2 | — | Fluted, tall only (issue #14, decisions 104–106), printed upright; 8 pointed flutes between ribs under a 21mm cap band, tapering to 13mm at the foot (14.5mm at the base strip), same slots as the plain facade |
| `facade_tall_half_fluted` | 76.2 × 21 × 90.2 | — | Half length, 4 flutes |
| `facade_low_full_spiked` | 152.4 × 22.2 × 39.4 | — | Spiked, low only (issue #19, decisions 118–126), printed upright; 8 ribs of large tapered spikes with a small spike between each pair, proud of a flare at the top and foot, same slots as the plain facade |
| `facade_low_half_spiked` | 76.2 × 22.2 × 39.4 | — | Half length, 4 ribs |

Stacked heights: support 76.2, plus a 14mm tile, gives a walkway at 90.2mm. The facade top is flush with the walkway, also at 90.2mm (decision 90).

## Walkway paving

Octagon-and-dot (4.8.8) paving on a 0.5" pitch runs edge to edge with no border, so it continues seamlessly across tile joints, on supports or as ground tiles (decisions 46–50). The dots sit 0.6mm below the octagons for jade accents. Groove width and depth are parameters (`OCT_GROOVE_W`, `OCT_GROOVE_D`, default 2 × 1mm); keep the width at least twice the depth so the flanks stay at 45° or flatter for on-edge printing.

![Two tiles side by side](docs/images/paving/tile_pair.png)

Preview: `xvfb-run -a openscad -o tile.png -D pair=true --imgsize=1600,820 --viewall --autocenter --projection=o --camera=0,0,0,0,0,0,500 tools/preview_tile.scad`

## Use

```sh
sudo apt-get install -y openscad
pip install -r tests/requirements.txt

tools/render_all.sh                       # all parts -> out/*.stl
tools/render_all.sh fit_test              # one part
openscad -o out/x.stl -D 'part="tile_full"' catalogue.scad

python -m pytest -v tests                 # renders and checks every part
```

## Tuning the fit (do this first)

1. Print `fit_test` and three `clip`s.
2. Join the two flat-slot coupons with a clip, then the two on-edge coupons. A clip should snap past the slot's detent and hold without forcing.
3. Drop the hole coupon over the peg coupon.
4. If something is too tight or too loose, copy `local.scad.example` to `local.scad` and adjust `FIT_CLEARANCE` (default 0.2). It sets the clip's and the peg hole's play; the slot keeps the reference shape.

## Options

`SPIKED_BLUNT_TOP` and `SPIKED_BLUNT_FOOT` (default `false`) give the spiked facades a 2mm blunt face at that edge instead of a sharp one: stronger and safer to handle, but less aggressive (decision 124). Set them in `local.scad`, or for one render:

`openscad -o out/x.stl -D 'part="facade_low_full_spiked"' -D SPIKED_BLUNT_TOP=true catalogue.scad`

## Layout

```text
catalogue.scad   part= selector, the only render entry point (sets $print_tf per part)
core/            standard.scad (constants) · grid.scad · slot.scad · peg.scad · clip.scad
hive/            Hive shape primitives (R3)
parts/           supports/ · tiles/ · facades/ · test/
tests/           specs.yaml · test_geometry.py · test_assembly.py · checks.py · conftest.py
tools/           render_all.sh
```

Each part echoes its slots (`SLOT`), pegs (`PEG`) and holes (`HOLE`) in its use frame and its print frame. The tests parse those echoes to check slot pitch, plastic around each slot, overhangs, and how parts line up when assembled.
