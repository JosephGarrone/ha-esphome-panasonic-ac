# CN-CNT protocol: what is decoded and what isn't

The CN-CNT port speaks UART at 9600 baud, 8E1, 5 V logic. The ESP polls every 5 s and the AC answers. A command is a control frame with the same 10 state bytes as the poll response; the AC doesn't acknowledge it, so the next poll is the only confirmation.

Every frame is `header, length, payload..., checksum`, where the checksum makes the sum of all bytes 0 (mod 256). Byte numbers below count the header as byte 0, which is how `log_unknown_bytes` reports them.

## Poll (ESP → AC)

`70 0A 00 00 00 00 00 00 00 00 00 00 86`

## Poll response (AC → ESP), 35 bytes

| Byte | Example | Meaning | Status |
|:-:|:-:|---|---|
| 0 | `70` | Header | decoded |
| 1 | `20` | Length (32) | decoded |
| 2 | `34` | Mode (high nibble: 0 auto, 2 dry, 3 cool, 4 heat, 6 fan) and power (low nibble 4 = on, 0 = off) | decoded |
| 3 | `2B` | Target temperature × 2 | decoded |
| 4 | `80` | Mild dry (`7F` on, `80` off) | decoded, may carry more |
| 5 | `50` | Fan speed (`30`–`70` = 1–5, `A0` = auto) | decoded |
| 6 | `19` | Swing: high nibble vertical, low nibble horizontal | decoded |
| 7 | `40` | Preset (bits 0x02 powerful, 0x04 quiet, 0x20 Auto Comfort), nanoeX 0x40, Econavi 0x10 | decoded |
| 8 | `00` | ? | **unknown** |
| 9 | `40` | ? | **unknown** |
| 10 | `00` | Eco (`40` on) | decoded |
| 11 | `00` | ? | **unknown** |
| 12 | `3E` | Operation state: high nibble mode, 0x04 compressor running | decoded (opt-in `compressor_action`) |
| 13 | `2D` | ? | **unknown** |
| 14 | `00` | Defrost (`02` while defrosting) | decoded |
| 15 | `00` | ? | **unknown** |
| 16 | `20` | ? | **unknown** |
| 17 | `85` | ? | **unknown** |
| 18 | `16` | Inside temperature (°C, signed, `80` = not supported) | decoded |
| 19 | `19` | Outside temperature (°C, signed, `80` = not supported) | decoded |
| 20 | `FF` | Separator? | always `FF` so far |
| 21 | `16` | Inside temperature, second source | decoded (fallback) |
| 22 | `19` | Outside temperature, second source | decoded (fallback) |
| 23 | `FF` | Separator? | always `FF` so far |
| 24 | `80` | ? (`80` = "not supported" for temperatures, so possibly a third pair of temperature sensors) | **unknown** |
| 25 | `80` | ? (as 24) | **unknown** |
| 26 | `FF` | Separator? | always `FF` so far |
| 27 | `80` | ? | **unknown** |
| 28 | `47` | Power, low byte | decoded |
| 29 | `02` | Power, high byte | decoded |
| 30 | `10` | Power offset: watts = byte 28 + 256 × byte 29 − byte 30 | decoded |
| 31 | `80` | ? changes over time | **unknown** |
| 32 | `03` | ? changes over time | **unknown** |
| 33 | `55` | ? changes over time | **unknown** |
| 34 | `8C` | Checksum | decoded |

## Good candidates for the unknown bytes

These are guesses to test, not findings:

- **24/25**: the `FF` separators split bytes 18–26 into three groups of two values, and the first two groups are inside/outside temperatures. Indoor coil (heat-exchanger) and outdoor pipe temperatures are the obvious candidates; `80` would mean this unit doesn't report them.
- **13**: changes with the operating state on some units. Compressor frequency or a target/limit value are candidates; compare it against the outdoor unit's sound while the compressor ramps.
  On a CS-RZ18RKR in Cool (room 25 °C): `30` and `32` alternate while the unit is off or just switched on, and it went `32` → `22` within a minute of dropping the setpoint from 24 °C to 16 °C. So bit 1 (`0x02`) flips on its own and bit 4 (`0x10`) cleared with the bigger demand, and setting it back to 24 °C (the room's own temperature) brought it back to `32`. `32` also showed right after switching off while the unit still drew 376 W. A guess that fits every change so far: `0x10` set means no cooling demand (thermostat satisfied), and `0x02` set means the outdoor unit is still running. Two checks would settle it: whether `32` drops to `30` once the outdoor unit stops at a satisfied setpoint, and whether Fan mode ever shows `22`.
- **16/17**: could be timer or error-code state. Set an on/off timer on the remote and watch them.
- **31–33**: change on their own over time. Possibly a running counter (operating hours, energy) or a second power figure. Log them over an hour of steady running.
- **8, 9, 11**: part of the 10-byte state block that is echoed back in commands, so they may hold settings the remote can change (timers, a filter flag, nanoe-G on models that have it).

## How to help

Turn on `raw_response` and `log_unknown_bytes` (see the README), open the web UI's log, and change one thing at a time on the IR remote. Each `Unknown byte N changed: XX -> YY` line ties a byte to what you just did. Please open an issue with the model number and the log lines.

## CN-WLAN (DNSK-P11)

On CN-WLAN the AC sends reports as key/length/value fields. Keys `0x21`, `0x32`, `0x34`, `0x35`, `0xBB` and `0xBE` are received but not decoded (logged at `VERBOSE`). The spreadsheets in `protocol/` hold the captures this was worked out from.
