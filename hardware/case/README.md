# Case for the ESP32-C6 SuperMini controller

A small two-part printed case for the [CN-CNT build](../../README.md#-build-guide-esp32-c6-supermini-on-cn-cnt):
the ESP32-C6 SuperMini and the 4-channel level shifter side by side, the
five-wire cable clamped where it leaves, and the USB-C port open at the same
end. About **33.7 × 36.8 × 19.6 mm**. Source:
[`src/ac_controller_case.scad`](src/ac_controller_case.scad) (OpenSCAD).

![Exploded view](renders/ac_controller_case_exploded.png)

| Assembled (lid shown see-through) | Lid underside |
|---|---|
| ![Assembled](renders/ac_controller_case_assembly.png) | ![Lid underside](renders/ac_controller_case_lid_underside.png) |

## How the boards are held

No screws go into the boards. Solder the pin headers with the **long legs
pointing down** and the black plastic spacer under the PCB, then solder the
wires to the short pin ends on the **top** side. In the base, every pin row
stands on a rail: the spacer rests on the rail and the legs drop into a slot
in it, which locates the board. Pegs under the lid stop 0.3 mm above the last
pin of each row (GPIO7/GPIO8 on the ESP, HV4/LV4 on the shifter, all unused),
so neither board can lift off its legs once the lid is on. On the ESP, the lid
also has a tongue that sits just over the USB-C receptacle.

The five cable wires leave through a notch next to the USB-C port. They lie
side by side in the notch and a ridged tongue on the lid squeezes them when
the lid is screwed down, so a tug on the cable doesn't reach the solder joints.
The ESP's antenna end faces the far wall with about 4 mm of air and nothing
else around it.

## Prints

| File (`print/`) | What it is | Orientation |
|---|---|---|
| `ac_controller_case.3mf` | both parts on one plate | as laid out |
| `ac_controller_case_base.3mf` | base: floor, walls, header rails, two corner bosses with M3 nut slots, USB-C opening, cable notch | upright, floor on the bed |
| `ac_controller_case_lid.3mf` | lid: locating lip, pegs, USB-C tongue, ridged cable clamp, diamond vents (the LEDs show through them) | plate on the bed |

No supports. 0.2 mm layers; I print it in PETG, which copes with the warmth
inside the indoor unit better than PLA.

**Build:** `pwsh .\build.ps1` on Windows (PowerShell 7.3+, OpenSCAD, Python),
or `./build.sh` on Linux/macOS. Both write the STLs to `stl/`, the 3MFs to
`print/` (both gitignored) and refresh the PNGs in `renders/`.

## Hardware

- 2× **M3×8** button head (ISO 7380)
- 2× **M3 nut**

## Assembly

1. Flash the ESP over USB first, with the AC **not** connected (see
   [Power](../../README.md#power)).
2. Solder the headers (legs down) and all the wiring. Trim the cable's black
   (+12 V) wire and heat-shrink it before it goes in.
3. Slide an M3 nut into the slot in each corner boss, from the inside.
4. Lower the ESP into its rails, USB-C into the opening in the end wall, and
   the shifter into its rails beside it, `HV1`/`LV1` end towards the USB-C wall
   and the HV row against the outer wall.
5. Lay the five cable wires flat and side by side in the notch next to the
   USB-C port, fold the loose wire inside, and put the lid on.
6. Two M3×8 through the lid into the nuts.

## Measure before you print

SuperMini boards and level shifters vary between sellers, so check these
against yours and change the values at the top of the `.scad` if they differ:

| Value | In the model | Where it came from |
|---|---|---|
| ESP32-C6 SuperMini PCB | 25.56 × 18.0 mm, 2 × 10 pins at 2.54 | [espboards.dev](https://www.espboards.dev/esp32/esp32-c6-super-mini/) |
| ESP pin rows | 15.24 mm apart, first pin 1.35 mm from the USB end | worked out from the size and pin count |
| USB-C receptacle | 8.94 × 3.26 mm, 1.0 mm past the PCB end | standard receptacle size; the overhang is a guess |
| Level shifter PCB | 15.1 × 12.6 mm, 2 × 6 pins | seller listing |
| Shifter pin rows | 10.16 mm apart | worked out from the width |
| PCB thickness | 1.0 (ESP), 1.6 (shifter) | typical, not measured |
| Pin header | 2.5 mm spacer, 3.0 mm short end, 6.0 mm legs | typical 2.54 mm header |

The rail slots are 1.0 mm wide (for 0.64 mm square pins) and 0.8 mm longer than
the pin row at each end, so a row that is 0.5 mm off still drops in. If you
trim the legs, lower `hdr_leg` and the case gets shorter by the same amount.

`part = "assembly"` or `"exploded"` previews the case with ghosts of the boards
and the cable (run the build once first: the previews import the exported STLs).
