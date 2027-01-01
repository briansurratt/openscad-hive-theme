// Catalogue: the single entry point for rendering parts.
//   openscad -o out/support_tall_full.stl -D 'part="support_tall_full"' catalogue.scad
// Every part is rendered in its print orientation, sitting on the bed at the origin.
// $print_tf maps a part's use frame to its print frame; slot_at() echoes both.

include <core/standard.scad>
use <core/clip.scad>
use <parts/supports/support.scad>
use <parts/tiles/tile.scad>
use <parts/risers/riser.scad>
use <parts/facades/facade.scad>
use <parts/test/fit_test.scad>
use <parts/test/spike_test.scad>

part = "support_tall_full"; // [clip, fit_test, spike_test, support_tall_full, support_tall_half, support_low_full, support_low_half, support_tall_3x3, support_low_3x3, tile_full, tile_half, facade_tall_full_plain, facade_tall_half_plain, facade_low_full_plain, facade_low_half_plain, facade_tall_full_fluted, facade_tall_half_fluted, facade_low_full_spiked, facade_low_half_spiked, riser_full]

PARTS = ["clip", "fit_test", "spike_test", "support_tall_full", "support_tall_half", "support_low_full", "support_low_half", "support_tall_3x3", "support_low_3x3", "tile_full", "tile_half", "facade_tall_full_plain", "facade_tall_half_plain", "facade_low_full_plain", "facade_low_half_plain", "facade_tall_full_fluted", "facade_tall_half_fluted", "facade_low_full_spiked", "facade_low_half_spiked", "riser_full"];

ID = [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]];
// Tile: stand on its use y = 0 edge, paving facing -Y in print (decision 38).
TILE_TF = [[1,0,0,0],[0,0,-1,TILE_T],[0,1,0,0],[0,0,0,1]];
// Clip: centred on its joint plane in use; shift so it sits at the origin.
CLIP_TF = [[1,0,0,SLOT_MOUTH_W / 2 - FIT_CLEARANCE],[0,1,0,SLOT_D - FIT_CLEARANCE],[0,0,1,0],[0,0,0,1]];
// Fluted facade: shift the relief (use y < 0) back onto the origin.
FLUTED_TF = [[1,0,0,0],[0,1,0,FLUTE_RELIEF],[0,0,1,0],[0,0,0,1]];
// Spiked facade: the same, by its foot's relief.
SPIKED_TF = [[1,0,0,0],[0,1,0,SPIKED_RELIEF],[0,0,1,0],[0,0,0,1]];

function ends_with(s, t) =
    let(k = len(s) - len(t))
    k >= 0 && len([for (i = [0 : len(t) - 1]) if (s[k + i] != t[i]) i]) == 0;

function print_tf(name) =
    (len(name) > 4 && name[0] == "t" && name[1] == "i") ? TILE_TF :  // every tile_* part
    ends_with(name, "_fluted") ? FLUTED_TF :
    ends_with(name, "_spiked") ? SPIKED_TF :
    name == "clip" ? CLIP_TF : ID;

module render_part(name) {
    $print_tf = print_tf(name);
    multmatrix($print_tf) {
        if (name == "clip") clip_shape();
        else if (name == "fit_test") fit_test();
        else if (name == "spike_test") spike_test();
        else if (name == "support_tall_full") support_tall_full();
        else if (name == "support_tall_half") support_tall_half();
        else if (name == "support_low_full") support_low_full();
        else if (name == "support_low_half") support_low_half();
        else if (name == "support_tall_3x3") support_tall_3x3();
        else if (name == "support_low_3x3") support_low_3x3();
        else if (name == "tile_full") tile_full();
        else if (name == "tile_half") tile_half();
        else if (name == "facade_tall_full_plain") facade_tall_full_plain();
        else if (name == "facade_tall_half_plain") facade_tall_half_plain();
        else if (name == "facade_low_full_plain") facade_low_full_plain();
        else if (name == "facade_low_half_plain") facade_low_half_plain();
        else if (name == "facade_tall_full_fluted") facade_tall_full_fluted();
        else if (name == "facade_tall_half_fluted") facade_tall_half_fluted();
        // passed on, because -D only reaches constants in this file
        else if (name == "facade_low_full_spiked") facade_low_full_spiked(SPIKED_BLUNT_TOP, SPIKED_BLUNT_FOOT);
        else if (name == "facade_low_half_spiked") facade_low_half_spiked(SPIKED_BLUNT_TOP, SPIKED_BLUNT_FOOT);
        else if (name == "riser_full") riser_full();
        else assert(false, str("unknown part: ", name, " (known: ", PARTS, ")"));
    }
}

render_part(part);
