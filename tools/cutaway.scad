// Cutaway of a catalogue part: keeps the half at y >= cut_y (print frame), to show
// hidden features such as socket roofs.
//   openscad -o cut.png -D 'part="riser_full"' -D cut_y=6.6 tools/cutaway.scad
use <../catalogue.scad>
part = "riser_full";
cut_y = 0;
intersection() {
    render_part(part);
    translate([-500, cut_y, -500]) cube(1000);
}
