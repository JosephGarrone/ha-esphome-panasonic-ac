"""Draws images/esp32-c6-supermini-wiring.svg.

    python tools/wiring_diagram.py blue,green,yellow,black,red images/esp32-c6-supermini-wiring.svg

The first argument is the cable colour of CN-CNT pins 1 to 5.
"""
import sys

# Cable colours by CN-CNT pin 1..5 (pin 1 = +5 V)
CABLE = sys.argv[1].split(",") if len(sys.argv) > 1 else ["blue", "green", "yellow", "black", "red"]
OUT = sys.argv[2] if len(sys.argv) > 2 else "wiring.svg"
HEX = {"blue": "#1f6fd1", "green": "#1e9e3a", "yellow": "#f2c40f", "black": "#222222",
       "red": "#d62828", "white": "#f4f4f4", "orange": "#f08c00", "purple": "#8e44ad",
       "brown": "#8b5a2b", "grey": "#8a8a8a", "cyan": "#17a2b8"}
FUNC = ["+5 V", "AC TX", "AC RX", "+12 V", "GND"]

W, H = 1280, 840
o = []
def add(s): o.append(s)

def wire(pts, colour, width=7):
    """Smooth cable through points: horizontal-first cubic segments."""
    d = f"M{pts[0][0]},{pts[0][1]}"
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y0 == y1 or x0 == x1:
            d += f" L{x1},{y1}"
        else:
            mx = (x0 + x1) / 2
            d += f" C{mx},{y0} {mx},{y1} {x1},{y1}"
    outline = "#000" if colour not in ("#222222",) else "#888"
    add(f'<path d="{d}" fill="none" stroke="{outline}" stroke-width="{width+2.5}" stroke-linecap="round" stroke-linejoin="round"/>')
    add(f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')

def pad(x, y, label, anchor, colour="#c9a227"):
    add(f'<circle cx="{x}" cy="{y}" r="7" fill="{colour}" stroke="#5a4a10" stroke-width="1.5"/>')
    add(f'<circle cx="{x}" cy="{y}" r="2.8" fill="#333"/>')
    dx = 14 if anchor == "start" else -14
    add(f'<text x="{x+dx}" y="{y+5}" class="pin" text-anchor="{anchor}">{label}</text>')

def text(x, y, s, cls="lbl", anchor="middle", extra=""):
    add(f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}" {extra}>{s}</text>')

add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Segoe UI, Helvetica, Arial, sans-serif">')
add("""<style>
.title{font-size:26px;font-weight:700;fill:#111}
.sub{font-size:15px;fill:#444}
.lbl{font-size:15px;fill:#111;font-weight:600}
.pin{font-size:13px;fill:#111;font-family:Consolas,Menlo,monospace;font-weight:600}
.pinw{font-size:13px;fill:#fff;font-family:Consolas,Menlo,monospace;font-weight:600}
.small{font-size:12.5px;fill:#333}
.warn{font-size:14px;fill:#b00000;font-weight:700}
</style>""")
add(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
text(40, 44, "Panasonic CN-CNT  ↔  BSS138 level shifter  ↔  ESP32-C6 SuperMini", "title", "start")
text(40, 70, "All boards drawn component side up. AC side runs at 5 V logic, ESP side at 3.3 V. The +12 V wire is never connected.", "sub", "start")

# ---------------- CN-CNT plug (left) ----------------
px, py0, pstep = 210, 300, 48
pins_y = [py0 + i * pstep for i in range(5)]
add(f'<rect x="{px-60}" y="{py0-40}" width="60" height="{4*pstep+80}" rx="6" fill="#f3f1ea" stroke="#777" stroke-width="2"/>')
text(px-30, py0-52, "JST PA (PAP-05V-S)", "lbl")
text(px-30, py0-34+0, "", "small")
text(px-30, pins_y[-1] + 62, "to AC CN-CNT", "small")
for i, y in enumerate(pins_y):
    add(f'<rect x="{px-46}" y="{y-12}" width="32" height="24" rx="3" fill="#fff" stroke="#999"/>')
    text(px-30, y+5, str(i+1), "pin")
    text(px-100, y+5, FUNC[i], "pin", "end") if False else None

# Function labels to the left of the lock tab column
for i, y in enumerate(pins_y):
    col = "#b00000" if i == 3 else "#111"
    add(f'<text x="{px-84}" y="{y+5}" class="pin" text-anchor="end" fill="{col}" style="fill:{col}">{i+1}: {FUNC[i]}</text>')

# ---------------- Level shifter (middle) ----------------
sx0, sy0 = 500, 250
sw, sh = 170, 300
add(f'<rect x="{sx0}" y="{sy0}" width="{sw}" height="{sh}" rx="10" fill="#1d3f8f" stroke="#0e2357" stroke-width="2"/>')
for k in range(4):
    add(f'<rect x="{sx0+sw/2-16}" y="{sy0+48+k*58}" width="32" height="20" rx="2" fill="#111"/>')
text(sx0+sw/2, sy0-14, "4-ch BSS138 level shifter", "lbl")
text(sx0+sw/2, sy0+sh+24, "HV side (5 V)  |  LV side (3.3 V)", "small")
hv_x, lv_x = sx0 + 22, sx0 + sw - 22
rows = [sy0 + 30 + i * 48 for i in range(6)]
hv_labels = ["HV4", "HV3", "GND", "HV", "HV2", "HV1"]
lv_labels = ["LV4", "LV3", "GND", "LV", "LV2", "LV1"]
for y, a, b in zip(rows, hv_labels, lv_labels):
    add(f'<circle cx="{hv_x}" cy="{y}" r="7" fill="#c9a227" stroke="#5a4a10" stroke-width="1.5"/><circle cx="{hv_x}" cy="{y}" r="2.8" fill="#333"/>')
    add(f'<circle cx="{lv_x}" cy="{y}" r="7" fill="#c9a227" stroke="#5a4a10" stroke-width="1.5"/><circle cx="{lv_x}" cy="{y}" r="2.8" fill="#333"/>')
    text(hv_x+14, y+5, a, "pinw", "start")
    text(lv_x-14, y+5, b, "pinw", "end")
HV = dict(zip(hv_labels, rows)); LV = dict(zip(lv_labels, rows))

# ---------------- ESP32-C6 SuperMini (right) ----------------
ex0, ey0, ew, eh = 900, 190, 190, 430
add(f'<rect x="{ex0}" y="{ey0}" width="{ew}" height="{eh}" rx="12" fill="#16181d" stroke="#000" stroke-width="2"/>')
add(f'<rect x="{ex0+ew/2-34}" y="{ey0-16}" width="68" height="46" rx="10" fill="#b9bcc2" stroke="#666" stroke-width="2"/>')
text(ex0+ew/2, ey0+12, "USB-C", "small", extra='style="fill:#222"')
add(f'<rect x="{ex0+ew/2-30}" y="{ey0+150}" width="60" height="60" rx="4" fill="#2a2d33" stroke="#555"/>')
add(f'<text x="{ex0+ew/2}" y="{ey0+185}" class="small" text-anchor="middle" style="fill:#ccc">C6</text>')
text(ex0+ew/2, ey0+eh+26, "ESP32-C6 SuperMini", "lbl")
left = ["TX", "RX", "0", "1", "2", "3", "4", "5", "6", "7"]
right = ["5V", "GND", "3V3", "20", "19", "18", "15", "14", "9", "8"]
erow = [ey0 + 60 + i * 38 for i in range(10)]
elx, erx = ex0 + 18, ex0 + ew - 18
for y, a, b in zip(erow, left, right):
    add(f'<circle cx="{elx}" cy="{y}" r="7" fill="#c9a227" stroke="#5a4a10" stroke-width="1.5"/><circle cx="{elx}" cy="{y}" r="2.8" fill="#333"/>')
    add(f'<circle cx="{erx}" cy="{y}" r="7" fill="#c9a227" stroke="#5a4a10" stroke-width="1.5"/><circle cx="{erx}" cy="{y}" r="2.8" fill="#333"/>')
    text(elx+14, y+5, a if not a.isdigit() else "GPIO" + a, "pinw", "start")
    text(erx-14, y+5, b if not b.isdigit() else "GPIO" + b, "pinw", "end")
EL = dict(zip(left, erow)); ER = dict(zip(right, erow))

# ---------------- wires: AC plug -> HV side ----------------
c = [HEX[n] for n in CABLE]
start = px - 14
wire([(start, pins_y[0]), (330, pins_y[0]), (hv_x, HV["HV"])], c[0])           # +5V -> HV
wire([(start, pins_y[1]), (hv_x, HV["HV2"])], c[1])                              # AC TX -> HV2
wire([(start, pins_y[2]), (hv_x, HV["HV1"])], c[2])                              # AC RX -> HV1
wire([(start, pins_y[4]), (hv_x, HV["GND"])], c[4])                              # GND -> GND
# +12V: cut short and insulated
wire([(start, pins_y[3]), (340, pins_y[3]+60)], c[3])
add(f'<rect x="332" y="{pins_y[3]+48}" width="46" height="26" rx="8" fill="#555" stroke="#000"/>')
text(345, pins_y[3]+66, "", "small")
add(f'<text x="350" y="{pins_y[3]+100}" class="warn" text-anchor="middle">+12 V: cut short,</text>')
add(f'<text x="350" y="{pins_y[3]+118}" class="warn" text-anchor="middle">heat-shrink, NOT connected</text>')
# cable colour names along the AC wires
for i, (n, y) in enumerate(zip(CABLE, pins_y)):
    if i == 3:
        continue
    add(f'<text x="{start+18}" y="{y-10}" class="small">{n}</text>')

# ---------------- wires: LV side -> ESP ----------------
wire([(lv_x, LV["LV1"]), (elx, EL["2"])], HEX["purple"], 6)                     # ESP TX
wire([(lv_x, LV["LV2"]), (elx, EL["3"])], HEX["cyan"], 6)                       # ESP RX
# power over the top of the ESP to its right-hand edge
wire([(hv_x, HV["HV"]), (hv_x+0, HV["HV"])], c[0], 1)  # no-op anchor
wire([(lv_x, LV["LV"]), (730, LV["LV"]), (730, 150), (1170, 150), (1170, ER["3V3"]), (erx, ER["3V3"])], HEX["orange"], 6)
wire([(lv_x, LV["GND"]), (750, LV["GND"]), (750, 130), (1150, 130), (1150, ER["GND"]), (erx, ER["GND"])], HEX["black"], 6)
wire([(hv_x, HV["HV"]), (hv_x, HV["HV"]+0)], c[0], 1)
# 5 V from HV pad: under the shifter, then up the far right to ESP 5V
wire([(hv_x, HV["HV"]), (470, HV["HV"]), (470, 680), (1210, 680), (1210, ER["5V"]), (erx, ER["5V"])], HEX["red"], 6)

# wire labels on the ESP side
text(800, LV["LV1"] + 32, "purple: GPIO2 (TX) → LV1 → AC RX", "small")
text(800, LV["LV1"] + 52, "cyan: AC TX → LV2 → GPIO3 (RX)", "small")
text(950, 122, "GND", "small"); text(950, 172, "3V3", "small")
text(850, 700, "5V (ESP 5V pin ← HV pad, powers the ESP from the AC)", "small")


# ---------------- inset: plug as you hold it ----------------
ix, iy = 60, 610
text(ix, iy - 14, "Plug held lock tab towards you, wires down", "lbl", "start")
add(f'<rect x="{ix}" y="{iy}" width="300" height="56" rx="6" fill="#f3f1ea" stroke="#777" stroke-width="2"/>')
add(f'<rect x="{ix+110}" y="{iy+8}" width="80" height="34" rx="4" fill="#e4e1d6" stroke="#777" stroke-width="1.5"/>')
text(ix+150, iy+31, "lock tab", "small")
for i in range(5):
    x = ix + 30 + i * 60
    wire([(x, iy + 56), (x, iy + 96)], c[i], 9)
    col = "#b00000" if i == 3 else "#111"
    add(f'<text x="{x}" y="{iy+116}" class="pin" text-anchor="middle" style="fill:{col}">{i+1}:{FUNC[i].replace(" ", "")}</text>')
    add(f'<text x="{x}" y="{iy+132}" class="small" text-anchor="middle">{CABLE[i]}</text>')

if CABLE[4] == "red" and CABLE[3] == "black":
    add(f'<text x="{ix}" y="{iy+156}" class="warn">On this cable red = GND and black = +12 V!</text>')
# ---------------- legend / notes ----------------
ny = 770
notes = [
    "⚠ Never plug in USB while connected to the AC: the SuperMini 5V pin",
    "    is tied to USB VBUS. Flash over USB first, then update over Wi-Fi.",
    "✓ Measure before connecting: pin 1 = +5 V and pin 4 = +12 V",
    "    against pin 5 (GND). Steps in the README.",
]
for i, s in enumerate(notes):
    text(520, ny - 50 + i * 22, s.replace(" ", "\u00a0"), "warn" if i < 2 else "sub", "start")
add("</svg>")
open(OUT, "w").write("\n".join(o))
print("wrote", OUT)
