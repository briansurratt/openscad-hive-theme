# Hive Ramparts

Parametric OpenSCAD terrain for 28–32mm tabletop wargaming, in the style of the jade Hive ramparts. Every piece is OpenLOCK / OpenForge compatible and prints on FDM in PLA without supports.

- Design: [docs/design.md](docs/design.md)
- Decisions: [decision-log.md](decision-log.md)

## Release 1: walking skeleton

| Part | Size (mm) | Notes |
|---|---|---|
| `floor_2x2` | 50.8 × 50.8 × 8.8 | 6mm base, 2mm stone top, 0.8mm raised border band to paint; 8 OpenLOCK ports |
| `wall_straight_2` | 50.8 × 18 × 76.2 | Stands on the floor surface inside the tile edge, outer face flush with the grid edge; 2 ports on the outer face |
| `fit_test` | 25.4 × 48.4 × 12 | 1-cell floor sample (2 ports) and a wall stub (1 port), about 8 cm³ |

## Use

```sh
sudo apt-get install -y openscad
pip install -r tests/requirements.txt

tools/render_all.sh                       # all parts -> out/*.stl
tools/render_all.sh fit_test              # one part
openscad -o out/x.stl -D 'part="floor_2x2"' catalogue.scad

python -m pytest -v tests                 # renders and checks every part
```

## Tuning the fit

1. Print `fit_test` twice and join the two plates with official OpenLOCK 5.4 clips.
2. If the clips are too tight or too loose, copy `local.scad.example` to `local.scad` and adjust `FIT_CLEARANCE` (default 0.2). Every mating surface moves with it.
3. The OpenLOCK slot dimensions in `core/openlock.scad` are marked `UNVERIFIED` until this print confirms them.

## Layout

```text
catalogue.scad   part= selector, the only render entry point
core/            standard.scad (constants) · grid.scad · openlock.scad · base.scad
hive/            Hive primitives (R2)
parts/           floors/ · walls/ · test/
tests/           specs.yaml · test_geometry.py · test_checks.py · checks.py
tools/           render_all.sh
.github/         CI: render, test, upload STLs
```

## Adding a part (TDD)

1. Add a row to `tests/specs.yaml` (footprint, height, slots, slot edges, bridges).
2. Add the name to `PARTS` and `render_part()` in `catalogue.scad`; run `pytest` and watch it fail.
3. Build the module under `parts/` until the tests pass.
