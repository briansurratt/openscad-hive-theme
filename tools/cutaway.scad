// Cutaway of a catalogue part: keeps the part at x >= cut_x and y >= cut_y (print frame), to show
// hidden features such as socket roofs.
//   openscad -o cut.png -D 'part="riser_full"' -D cut_y=6.6 tools/cutaway.scad
include <../core/standard.scad>
use <../catalogue.scad>
part = "riser_full";
cut_y = 0;
cut_x = 0;
intersection() {
    render_part(part);
    translate([cut_x - EPS, cut_y - EPS, -500]) cube(1000);
}
