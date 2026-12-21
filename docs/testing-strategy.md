# Testing strategy

How we know a part is right before, during and after it is printed. This describes the setup as it stands (decision 101); change it here when the setup changes.

## Principles

- **Test first.** A new part or change starts as a failing test: a `specs.yaml` entry, an assembly check or a part-specific test. Then the OpenSCAD changes until CI is green, then refactor with the tests holding (design doc §8, `CLAUDE.md`).
- **Test the exported STL, not the source.** Every check runs against the mesh OpenSCAD actually produces, in the orientation it will print.
- **Parts describe themselves.** Each part echoes its slots, pegs and holes (`SLOT`, `PEG`, `HOLE`), in its use frame and its print frame (V2R1-13). Tests read the echoes, so assembly checks never re-derive positions by hand.
- **Constants have one home.** `tests/conftest.py` parses `core/standard.scad`, so tests and parts share `MODULE`, `SLOT_PITCH`, `MIN_FEATURE` and the rest.
- **Small steps, cheap checks first.** Fast automated checks catch most mistakes; renders catch what geometry tests can't see; a print settles what only plastic can tell us.

## The layers

```mermaid
flowchart TB
    P["6 · Print checks<br/>Brian prints · pending-print issues"]
    I["5 · Issue images<br/>before / after / close-up renders on every component issue"]
    V["4 · CI previews<br/>tools/previews.txt · base vs head"]
    A["3 · Assembly tests<br/>parts line up with each other"]
    S["2 · Part tests<br/>specs.yaml rules + part-specific tests"]
    U["1 · Checker unit tests<br/>synthetic meshes"]
    U --> S --> A --> V --> I --> P
```

Lower layers are automatic, fast and run on every push. Higher layers need a person's eyes or a printer, so they are slower and fewer.

### 1. Checker unit tests

`tests/checks.py` holds the pure geometry checks (overhang angle, slot envelope). `tests/test_checks.py` proves them on synthetic meshes: a flat ceiling and a 60° slope fail, a 45° slope passes, an exemption removes faces. When a checker changes, its unit test changes first.

### 2. Part tests

Every part listed in `tests/specs.yaml` gets the rules in `tests/test_geometry.py`, parametrised by the `part` fixture:

| Test | Rule |
|------|------|
| `test_renders_within_budget` | OpenSCAD renders the part in under 120 s |
| `test_no_openscad_warnings` | No `WARNING` lines in the render log |
| `test_sits_at_origin` | Print-frame part sits on the bed at the origin |
| `test_footprint`, `test_height` | Bounding box matches the spec expressions (±0.05mm) |
| `test_watertight` | Closed mesh with positive volume |
| `test_no_overhang_beyond_limit` | Nothing steeper than `MAX_OVERHANG` (45°), except on the bed and inside slot envelopes (V2R1-5) |
| `test_slot_count` | Slot count and kinds (`flat`, `edge`) match the spec |
| `test_slots_on_pitch` | Slots sit at 1.5" + k × 3" along their face (decision 34) |
| `test_slot_material` | At least `MIN_FEATURE` (1.6mm) of plastic round every slot |
| `test_peg_and_hole_counts` | Peg and hole counts match the spec |
| `test_volume_budget` | Optional `max_volume_cm3` as a print-time proxy |

A new part usually starts here: add its `specs.yaml` entry, watch it fail because the part doesn't exist, then build it.

Rules that apply to only some parts live in their own files: `test_paving.py` (octagon-and-dot pitch, groove flanks, dot depth, sections through the tile mesh) and one file per support variant (`test_support_half.py`, `test_support_low.py`, `test_support_3x3.py` and so on) for frame details such as braces, top bars and open centres.

### 3. Assembly tests

`tests/test_assembly.py` and the per-variant files check that parts fit each other, using the use-frame echoes:

- facade back slots meet the support's front slots, also staggered ±3" (decision 40);
- facade end slots face each other;
- tile holes sit over support pegs; bottom sockets sit under pegs; riser pegs and sockets match;
- heights stack (support + tile = walkway = facade height);
- peg fits hole and clip = slot minus `FIT_CLEARANCE`;
- mixed runs (full beside half, 3x3 beside full) keep the 3" pitch and a flush top.

These are what stop a change to one part from quietly breaking its neighbours.

### 4. CI previews

Renders let a person see what the geometry tests can't, such as how paving reads or whether a brace looks right.

- `tools/previews.txt` lists views: name, `head` or `base`, scad file, `-D` defines, camera, extra flags.
- `head` views render from the branch; `base` views render from a worktree of the base branch, so a pair gives before and after images of the same view.
- Helper scenes (`tools/preview_*.scad`, `tools/cutaway.scad`) set up runs, stacks and sections.
- CI uploads the PNGs and STLs as artifacts. Where artifacts can't be downloaded (cloud sessions), put `[dump-previews]` in the commit message and CI base64-dumps every PNG into the job log.

### 5. Issue images

Every issue that produces or changes a component gets renders attached (decision 60, `CONTRIBUTING.md`): a before render from `main` when an existing component changes, an after render, and close-ups of small details such as slots, pegs and grooves. The component issue template has a checkbox for each, and an issue isn't done until the boxes that apply are ticked (decision 89). Images are committed under `docs/images/issues/<n>/`.

### 6. Print checks

Some things only plastic answers: clip snap and strength, slot seat, tile edge joins, how fine grooves print on edge.

- Each open question of this kind is an issue labelled `pending-print` (decision 58).
- Brian prints the part and reports the result.
- The outcome is logged as a decision (for example decisions 44, 56 and 91) and the issue is closed, or the result feeds a change that goes back through layers 1 to 5.
- Values that are still unconfirmed by print stay parameters (`FIT_CLEARANCE`, `FRAME_T`) so a result changes one number, not the geometry.

## The pipeline

```mermaid
flowchart LR
    push[Push or PR] --> install[Install OpenSCAD,<br/>xvfb, Python deps]
    install --> render["tools/render_all.sh<br/>every part in PARTS → out/*.stl"]
    render --> pytest["pytest -v tests<br/>layers 1–3"]
    pytest --> base[Worktree of base branch]
    base --> previews["tools/render_previews.sh<br/>layer 4"]
    previews --> dump{"[dump-previews]<br/>in commit?"}
    dump -- yes --> log[PNGs base64 in job log]
    dump -- no --> art
    log --> art[Artifacts:<br/>previews + STLs]
```

`.github/workflows/build.yml` runs on every push and pull request. Previews and artifact upload run even when tests fail, so a red build still shows what went wrong.

## Working a component issue

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant CI
    participant Brian
    Dev->>Dev: Render "before" from main (if changing a part)
    Dev->>Dev: Write failing spec / test
    Dev->>CI: Push: red
    Dev->>Dev: Change OpenSCAD until green, refactor
    Dev->>Dev: Add preview rows (base/head pairs, close-ups)
    Dev->>CI: Push: green, previews rendered
    Dev->>Brian: PR + after and close-up images on the issue
    Brian->>Brian: Review, merge
    Brian->>Brian: Print (pending-print if needed)
    Brian->>Dev: Result → decision log
```

## Running locally

```sh
pip install -r tests/requirements.txt
tools/render_all.sh                    # all parts, or name some
python -m pytest -v tests              # renders what it needs, then checks
python -m pytest tests -k support_low  # one area
xvfb-run -a tools/render_previews.sh   # PNGs to out/previews/ (set BASE_DIR for base views)
```

`conftest.py` renders each part once per session and caches it; set `OPENSCAD` to use another binary.

## Known gaps

- No automatic check of how a part looks; previews and issue images rely on review.
- Overhang and material checks are geometric proxies; slicer behaviour (bridging, first layer, brim) is only tested by printing.
- The render budget (120 s per part) will tighten as relief and curved parts arrive; watch it in CI logs.
