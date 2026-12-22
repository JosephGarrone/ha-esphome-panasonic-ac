// Case for the CN-CNT controller: an ESP32-C6 SuperMini and a 4-channel
// BSS138 level shifter, both on ordinary 2.54 mm pin headers.
//
// The boards are soldered with the header's long legs pointing DOWN and the
// black plastic spacer under the PCB; the wires go on the short pin ends on
// the top side. In the base, each pin row stands on a rail: the spacer sits on
// the rail and the legs drop into a slot in it, which locates the board.
// Pegs under the lid stop just above the unused end pins, so a board can't
// lift off its legs once the lid is on. No glue, no screws in the boards.
//
// Two prints, no supports:
//   base - floor, walls, rails, two corner bosses with M3 nut slots, the USB-C
//          opening (ESP end) and the cable notch next to it
//   lid  - plate with a locating lip, the pegs, a tongue over the USB-C plug
//          and a ridged tongue that clamps the five cable wires in the notch
//          (strain relief); diamond vents over both boards. Prints plate down.
// Hardware: 2x M3x8 button head (ISO 7380) + 2x M3 nut.
//
// Board sizes (MEASURE yours before printing, sellers differ):
//   ESP32-C6 SuperMini 25.56 x 18.0, 2 x 10 pins at 2.54, rows 15.24 apart
//     (espboards.dev; the row spacing and the end margins follow from the
//     size and the pin count). USB-C size is the standard 8.94 x 3.26
//     receptacle; how far it overhangs the PCB end is estimated.
//   Level shifter 15.1 x 12.6 (seller listing), 2 x 6 pins, rows 10.16 apart
//     (estimated from the width).
//   PCB thicknesses and the header (2.5 spacer, 3.0 short end, 6.0 long legs)
//     are typical values, not measured.
//
// x along the case from the inside of the USB-C end wall, y across from the
// inside of the wall on the ESP side, z up from the bottom of the floor.
//
//   openscad -o base.stl -D 'part="base"' ac_controller_case.scad
//   part = "base" | "lid" | "assembly" | "exploded" (previews with ghost boards)
part = "assembly";
$fn = 40;

// ---------------------------------------------------------------- BOARDS
pitch    = 2.54;
esp_l    = 25.56;   // ESP32-C6 SuperMini
esp_w    = 18.0;
esp_t    = 1.0;     // est. PCB thickness
esp_n    = 10;      // pins per row
esp_row  = 15.24;   // between the two rows
usb_w    = 8.94;    // USB-C receptacle
usb_h    = 3.26;
usb_l    = 7.35;
usb_over = 1.0;     // est. receptacle past the PCB end
ls_l     = 15.1;    // level shifter (pins run along this edge)
ls_w     = 12.6;
ls_t     = 1.6;     // est.
ls_n     = 6;
ls_row   = 10.16;   // est.

hdr_sp   = 2.5;     // header plastic spacer height and width
hdr_up   = 3.0;     // short pin end above the spacer (through the PCB)
hdr_leg  = 6.0;     // long legs below the spacer (trim them shorter if you like)

// ---------------------------------------------------------------- CASE
clr      = 0.3;     // board to wall, per side
wall     = 1.8;
floor_t  = 1.6;
lid_t    = 1.6;
gap      = 2.0;     // between the ESP and the shifter
rail_w   = 3.0;
slot_w   = 1.0;     // pins are 0.64 square
slot_end = 0.8;     // slot past the end pin centres (locates the board in x to ~0.5)
wire_room = 4.5;    // above the pin tops for wire, solder and heat-shrink
peg_gap  = 0.3;     // lid peg to pin top
boss     = 7.0;     // corner boss, from the inside corner
m3_hole  = 3.4;
m3_tap   = 3.2;     // below the nut, for the screw tip
nut_af   = 5.7;
nut_t    = 2.6;
fit      = 0.2;     // lid tongues / lip to the base
lip_h    = 1.5;
lip_w    = 1.2;
wire_d   = 1.0;     // one cable wire (JST PA cables are 26-28 AWG)
cab_w    = 6.0;     // notch width: five wires side by side
cab_d    = 2.2;     // notch depth below the rim
cab_grip = 0.6;     // ridge tips to notch floor (squeezes a 1.0 mm wire)
plug_w   = 12.6;    // recess for the USB-C plug's overmould
plug_h   = 7.0;
plug_d   = 1.2;

// ---------------------------------------------------------------- DERIVED
z_sp   = floor_t + hdr_leg + 0.4;          // rail top = spacer bottom
z_pcb  = z_sp + hdr_sp;                    // underside of both PCBs
z_pin  = z_pcb + hdr_up - 0.0;             // pin tops (spacer top + short end)
H      = z_pin + wire_room;                // rim of the base
esp_x  = clr;                              // ESP PCB, USB-C end at x = esp_x
esp_y  = clr;
esp_p0 = (esp_l - (esp_n - 1) * pitch) / 2;
esp_m  = (esp_w - esp_row) / 2;
ls_y   = esp_y + esp_w + gap;
W      = ls_y + ls_w + clr;                // inside width
ls_x   = boss + 0.5;
ls_p0  = (ls_l - (ls_n - 1) * pitch) / 2;
ls_m   = (ls_w - ls_row) / 2;
L      = max(esp_x + esp_l + clr, ls_x + ls_l + 0.5 + boss);   // inside length
usb_cy = esp_y + esp_w / 2;
usb_zc = z_pcb + esp_t + usb_h / 2;
cab_y  = W - boss - 0.5 - cab_w;           // cable notch, beside the first boss
bosses = [[boss / 2 + 0.1, W - boss / 2 - 0.1], [L - boss / 2 - 0.1, W - boss / 2 - 0.1]];
nut_z  = H - 2.8 - nut_t;                  // nut pocket bottom (M3x8: 1.6 lid + 2.8 + nut + tip)

// pin rows: [x of first pin, y, count, z of the board underside]
rows = [[esp_x + esp_p0, esp_y + esp_m,         esp_n],
        [esp_x + esp_p0, esp_y + esp_w - esp_m, esp_n],
        [ls_x + ls_p0,   ls_y + ls_m,           ls_n],
        [ls_x + ls_p0,   ls_y + ls_w - ls_m,    ls_n]];

echo(str("case outside ", L + 2 * wall, " x ", W + 2 * wall, " x ", H + lid_t,
         " mm; base rim ", H, ", PCB underside ", z_pcb, ", pin tops ", z_pin));

// ---------------------------------------------------------------- HELPERS
module rrect(x0, y0, x1, y1, r) {
    hull() for (x = [x0 + r, x1 - r], y = [y0 + r, y1 - r]) translate([x, y]) circle(r);
}

module diamond_lattice(w, h, a = 1.4, web = 1.0) {   // whole diamonds in [0..w] x [0..h]
    p = 2 * a + web * sqrt(2);
    for (k = [0, 1], i = [0 : ceil(w / p)], j = [0 : ceil(h / p)]) {
        x = i * p + k * p / 2; y = j * p + k * p / 2;
        if (x >= a + web && x <= w - a - web && y >= a + web && y <= h - a - web)
            translate([x, y]) polygon([[0, -a], [a, 0], [0, a], [-a, 0]]);
    }
}

module vents(x0, y0, x1, y1, z0, t, a = 1.4, web = 1.0) {
    translate([x0, y0, z0]) linear_extrude(t) diamond_lattice(x1 - x0, y1 - y0, a, web);
}

// ---------------------------------------------------------------- BASE
module base() {
    difference() {
        union() {
            difference() {
                linear_extrude(H) rrect(-wall, -wall, L + wall, W + wall, 2);
                translate([0, 0, floor_t]) cube([L, W, H]);
            }
            // rails under the pin rows
            for (r = rows) translate([r[0] - pitch / 2 - 0.4, r[1] - rail_w / 2, 0])
                cube([(r[2] - 1) * pitch + pitch + 0.8, rail_w, z_sp]);
            // corner bosses for the lid screws
            for (b = bosses) translate([b[0] - boss / 2 - 0.1, b[1] - boss / 2 - 0.1, 0])
                cube([boss + 0.2, boss + 0.2, H]);
        }
        // leg slots
        for (r = rows) translate([r[0] - slot_end, r[1] - slot_w / 2, floor_t])
            cube([(r[2] - 1) * pitch + 2 * slot_end, slot_w, z_sp]);
        // M3: clearance above the nut, nut slot open towards the cavity, tap hole below
        for (b = bosses) translate([b[0], b[1], 0]) {
            translate([0, 0, nut_z]) cylinder(d = m3_hole, h = H);
            translate([0, 0, nut_z - 3.5]) cylinder(d = m3_tap, h = 4);
            translate([0, 0, nut_z]) {
                rotate(30) cylinder(d = nut_af / cos(30), h = nut_t, $fn = 6);
                translate([-nut_af / 2, -boss, 0]) cube([nut_af, boss, nut_t]);
            }
        }
        // USB-C: notch open to the rim, recess for the plug's overmould outside
        translate([-wall - 1, usb_cy - usb_w / 2 - 0.4, usb_zc - usb_h / 2 - 0.4])
            cube([wall + 2, usb_w + 0.8, H]);
        translate([-wall - 0.01, usb_cy, usb_zc]) rotate([0, 90, 0])
            linear_extrude(plug_d) rotate(90) rrect(-plug_w / 2, -plug_h / 2, plug_w / 2, plug_h / 2, 2.5);
        // cable notch
        translate([-wall - 1, cab_y, H - cab_d]) cube([wall + 2, cab_w, cab_d + 1]);
        // floor vents between the rails
        vents(1.5, esp_y + esp_m + rail_w / 2 + 0.5, L - 1.5, esp_y + esp_w - esp_m - rail_w / 2 - 0.5, -1, floor_t + 2);
        vents(ls_x, ls_y + ls_m + rail_w / 2 + 0.3, ls_x + ls_l, ls_y + ls_w - ls_m - rail_w / 2 - 0.3, -1, floor_t + 2, 1.0, 0.9);
    }
}

// ---------------------------------------------------------------- LID
// Built upside up (plate on top at z = H .. H + lid_t), flipped for printing.
module lid() {
    tongue_usb_bot = usb_zc + usb_h / 2 + 0.3;
    difference() {
        union() {
            translate([0, 0, H]) linear_extrude(lid_t) rrect(-wall, -wall, L + wall, W + wall, 2);
            // locating lip inside the walls, cut back round the bosses and the cable entry
            difference() {
                translate([0, 0, H - lip_h]) linear_extrude(lip_h + 0.01) difference() {
                    translate([fit, fit]) square([L - 2 * fit, W - 2 * fit]);
                    translate([fit + lip_w, fit + lip_w]) square([L - 2 * fit - 2 * lip_w, W - 2 * fit - 2 * lip_w]);
                }
                for (b = bosses) translate([b[0] - boss / 2 - 0.1 - fit, b[1] - boss / 2 - 0.1 - fit, 0])
                    cube([boss + 0.2 + 2 * fit, boss + 0.2 + 2 * fit, 2 * H]);
                translate([-1, cab_y - 1, 0]) cube([lip_w + 2, cab_w + 2, 2 * H]);
            }
            // tongue over the USB-C receptacle
            translate([-wall, usb_cy - usb_w / 2 - 0.4 + fit, tongue_usb_bot])
                cube([wall - 0.01, usb_w + 0.8 - 2 * fit, H - tongue_usb_bot + 0.01]);
            // cable clamp tongue with ridges across the wires
            translate([-wall, cab_y + fit, H - cab_d + cab_grip + 0.5])
                cube([wall - 0.01, cab_w - 2 * fit, cab_d - cab_grip - 0.5 + 0.01]);
            for (x = [-wall + 0.45, -0.45]) translate([x, cab_y + fit, H - cab_d + cab_grip + 0.5])
                rotate([-90, 0, 0]) linear_extrude(cab_w - 2 * fit)
                    polygon([[-0.45, 0], [0.45, 0], [0, 0.5]]);
            // pegs over the last pin of every row (unused pins: GPIO7/GPIO8 on the ESP, HV4/LV4)
            for (r = rows) translate([r[0] + (r[2] - 1) * pitch - 1, r[1] - 1, z_pin + peg_gap])
                cube([2, 2, H - z_pin - peg_gap + 0.01]);
        }
        // screw holes
        for (b = bosses) translate([b[0], b[1], H - 1]) cylinder(d = m3_hole, h = lid_t + 2);
        // the plug recess continues into the USB tongue
        translate([-wall - 0.01, usb_cy, usb_zc]) rotate([0, 90, 0])
            linear_extrude(plug_d) rotate(90) rrect(-plug_w / 2, -plug_h / 2, plug_w / 2, plug_h / 2, 2.5);
        // vents over the ESP (lets the LEDs show) and over the shifter
        vents(3, esp_y + esp_m + 2, L - 3, esp_y + esp_w - esp_m - 2, H - 1, lid_t + 2);
        vents(ls_x + 1, ls_y + ls_m + 1.2, ls_x + ls_l - 2.5, ls_y + ls_w - ls_m - 1.2, H - 1, lid_t + 2, 1.0, 0.9);
    }
}

// ---------------------------------------------------------------- GHOSTS
module header(r) {
    color("#222") translate([r[0] - pitch / 2, r[1] - hdr_sp / 2, z_sp]) cube([r[2] * pitch, hdr_sp, hdr_sp]);
    color("gold") for (i = [0 : r[2] - 1]) translate([r[0] + i * pitch - 0.32, r[1] - 0.32, z_sp - hdr_leg])
        cube([0.64, 0.64, hdr_leg + hdr_sp + hdr_up]);
}

module ghosts() {
    color("#2a4d8f") translate([esp_x, esp_y, z_pcb]) cube([esp_l, esp_w, esp_t]);
    color("silver") translate([esp_x - usb_over, usb_cy - usb_w / 2, z_pcb + esp_t]) cube([usb_l, usb_w, usb_h]);
    color("#ddd") translate([esp_x + esp_l - 4, usb_cy - 3, z_pcb + esp_t]) cube([2, 6, 1]);   // antenna
    color("#1d7a3a") translate([ls_x, ls_y, z_pcb]) cube([ls_l, ls_w, ls_t]);
    for (r = rows) header(r);
    // the five cable wires through the notch
    color("#36c") for (i = [0 : 4]) translate([-8, cab_y + 0.6 + i * 1.05 + wire_d / 2, H - cab_d + wire_d / 2])
        rotate([0, 90, 0]) cylinder(d = wire_d, h = 12);
}

// ---------------------------------------------------------------- PARTS
module lid_print() { translate([0, 0, H + lid_t]) rotate([180, 0, 0]) lid(); }

if (part == "base") base();
else if (part == "lid") lid_print();
else if (part == "lid_in_place") lid();
else if (part == "ghosts") ghosts();
// Previews, from exported meshes so the colours come out right
// (build.ps1 exports ../stl/ac_controller_case_base.stl and _lid_in_place.stl first):
else if (part == "assembly") {
    color("#2b2b2b") import("../stl/ac_controller_case_base.stl");
    ghosts();
    color("#4a4a4a", 0.35) import("../stl/ac_controller_case_lid_in_place.stl");
}
else if (part == "exploded") {
    color("#2b2b2b") import("../stl/ac_controller_case_base.stl");
    ghosts();
    color("#4a4a4a") translate([0, 0, 16]) import("../stl/ac_controller_case_lid_in_place.stl");
}
else if (part == "lid_under") color("#4a4a4a") import("../stl/ac_controller_case_lid.stl");
