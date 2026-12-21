# Contributing

Work is planned as GitHub issues under one milestone per release (v0.*n* = design v2 release R*n*, decision 57). Every question and decision goes in [decision-log.md](decision-log.md). How parts are tested, from pytest to print checks, is in [docs/testing-strategy.md](docs/testing-strategy.md).

## Working on an issue: images are required

These rules apply to everyone who works an issue, people and agents alike (decision 60).

1. **Before you start**, if the issue changes an existing component or sub-component, render the component as it exists now and attach the image to the issue.
2. **When you finish**, if the issue produces a new component or changes one, render the result and attach it to the issue.
3. **Close-ups**: if the change has significant small details (slots, pegs, grooves, paving texture, relief), attach close-up renders of those details too, before and after.

Example: for the octagon paving change, the issue would first get a render of the tile with the old 1.5" stone slab pattern, then, when the work was done, renders of the new tiles with octagon-and-dot paving, plus close-ups of the octagons, dots and grooves.

### How to make and attach the images

- Render with OpenSCAD in preview mode, for example:
  `xvfb-run -a openscad -o out.png -D 'part="tile_full"' --imgsize=1600,1200 --viewall --autocenter catalogue.scad`
  For a close-up, set `--camera` on the detail instead of `--viewall`. `tools/preview_tile.scad` shows a camera set up for tiles.
- Render the "before" images from `main` before you change anything.
- Commit the images under `docs/images/issues/<issue number>/` (`before-*.png`, `after-*.png`, `closeup-*.png`) on the working branch, and embed them in an issue comment with their raw GitHub URLs, so they show in the issue. Uploading through the GitHub web UI works too.
- An issue isn't done until its images are attached.
