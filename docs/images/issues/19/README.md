# Issue 19: spiked facade

## Kit sheet reference

Brian's piece, close up, with the longer version below it:

![Ribbed trim piece from the kit sheet, features numbered 1 to 8](../../reference/kit-sheet-spiked-features.png)

Where it is on the kit sheet:

![Kit sheet with the chosen piece outlined](../../reference/kit-sheet-spiked-location.png)

Feature 5 (strands between the ribs) is painted, not raised (decision 118).

## Shape

Previews and scale drawing (decisions 118 to 126). These are shape previews, not renders of the OpenSCAD part, so clip slots aren't shown. Brian confirmed the drawing (decision 126).

![Previews, side view and top view of the spiked facade, sharp and blunt](spiked-spec-sheet.png)

## Flare options

Option C was chosen (decision 125):

![Three flare shapes: shallow arc, quarter circle, and quarter circle at the foot only](spiked-flare-options.png)

## Renders of the built parts

From CI for PR #116. New parts, so there are no before images.

**After:** full and half, sharp edges (the default)

![Full spiked facade](spiked_full_after.png)
![Half spiked facade](spiked_half_after.png)

**Front and left end:** the large spikes meet at mid-height; 21mm deep at the top, 22.2mm at the foot

![Front view](spiked_front_after.png)
![End view](spiked_end_after.png)

**Both blunt options on:** 2mm faces at the top and the foot

![Blunt edges](spiked_half_blunt.png)

**Close-ups:** top, foot, and the foot with a blunt edge

![Top close-up](spiked_top_closeup.png)
![Foot close-up](spiked_foot_closeup.png)
![Blunt foot close-up](spiked_blunt_closeup.png)

**In a run:** a full and a half facade on low supports, and the joint between them

![In a run](spiked_in_run_after.png)
![Joint close-up](spiked_joint_closeup.png)

**Back:** same slots as the plain low facade

![Back view](spiked_back_after.png)
