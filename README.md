<div align="center">

# ESPHome Panasonic AC

### Local control for Panasonic air conditioners via ESPHome

[![ESPHome][esphome-badge]][esphome-url]
[![Home Assistant][ha-badge]][ha-url]

</div>

---

An open source alternative for the Panasonic wi-fi adapter that works locally without the cloud. Provides a drop-in replacement for the Panasonic DNSK-P11 and CZ-TACG1 wifi modules using an ESP32 via the UART interface.

<p align="center">🚀 <a href="#-software-installation">Installation</a> · ⚙️ <a href="#️-configuration">Configuration</a> · 🧩 <a href="#example-configuration">Examples</a> · 📜 <a href="CHANGELOG.md">Changelog</a></p>

---

## Table of Contents

- [About this fork](#️-about-this-fork)
- [Migrating from DomiStyle](#-migrating-from-domistyleesphome-panasonic-ac)
- [Build guide: ESP32-C6 SuperMini on CN-CNT](#-build-guide-esp32-c6-supermini-on-cn-cnt)
- [Web UI and device name](#-web-ui-and-device-name)
- [Updating over Wi-Fi](#-updating-over-wi-fi)
  - [Adding it to Home Assistant](#adding-it-to-home-assistant)
- [Features](#-features)
- [Supported hardware](#-supported-hardware)
- [Requirements](#-requirements)
- [Software installation](#-software-installation)
- [Configuration](#️-configuration)
  - [All options](#all-options)
  - [Entities and supported values](#entities-and-supported-values)
  - [Example configuration](#example-configuration)
  - [Daily energy consumption (kWh)](#daily-energy-consumption-kwh)
  - [Temperature offsets](#temperature-offsets)
  - [Command verification (CNT)](#command-verification-cnt)
  - [8/15 °C heating (CNT)](#815-c-heating-cnt)
  - [Helping decode the protocol (CNT)](#helping-decode-the-protocol-cnt)
- [Hardware installation](#-hardware-installation)

---

## 🛠️ About this fork

This is my fork of [duczz/ha-esphome-panasonic-ac](https://github.com/duczz/ha-esphome-panasonic-ac), which is itself a maintained, modernised fork of [DomiStyle/esphome-panasonic-ac](https://github.com/DomiStyle/esphome-panasonic-ac). duczz's version brought it up to ESPHome 2026.x and added the Auto Comfort preset, the inside temperature sensor, compressor-based climate action, live temperature offsets, command verification and 8/15 °C heating.

On top of that, this fork adds:

* a complete [build guide](#-build-guide-esp32-c6-supermini-on-cn-cnt) for an ESP32-C6 SuperMini on CN-CNT, with a parts list, pinouts, wiring diagram and the measurements to take before you plug in
* a [web UI](#-web-ui-and-device-name) on the device itself, showing the live state and the live log, with controls
* the hostname and friendly name can be set at run time from the web UI or Home Assistant (`runtime_name` component)
* bug fixes, see the [CHANGELOG.md](CHANGELOG.md)
* CI that builds the ESP32-C6 firmware and runs the simulated-AC tests on every push

---

## 🔄 Migrating from DomiStyle/esphome-panasonic-ac

1. **Change `external_components`** in your YAML:
   ```yaml
   external_components:
     - source:
         type: git
         url: https://github.com/JosephGarrone/ha-esphome-panasonic-ac
       components: [panasonic_ac]
   ```

2. **Clear ESPHome build cache**: Click **Clean Build Files** in the ESPHome dashboard (three-dot menu on your device). Without this, ESPHome uses the cached old component.

3. **Update YAML lambdas** if you access `custom_fan_mode` or `custom_preset` in `on_state` or other lambdas:
   ```cpp
   // Old (crashes in ESPHome 2026.x):
   if (id(ac).custom_fan_mode.has_value()) {
     std::string fan_mode = id(ac).custom_fan_mode.value();

   // New:
   auto fan_mode = id(ac).get_custom_fan_mode();
   if (!fan_mode.empty()) {
     // fan_mode is a StringRef, compare directly with "..."
   ```
   **Do NOT compare with `nullptr`** — `StringRef` comparison with `nullptr` causes a crash.

4. **Compile and flash**.

## 🧰 Build guide: ESP32-C6 SuperMini on CN-CNT

This is the build I use: an ESP32-C6 SuperMini, a 4-channel BSS138 level shifter and a 5-pin JST PA cable plugged into the AC's **CN-CNT** port (the port the CZ-TACG1 adapter uses). The parts cost well under AU$20, and the result fits where the original adapter sat. It runs my **Panasonic CS-RZ18RKR**: state, control, temperatures and power all work, and updates over Wi-Fi were tested on it running from the AC's own 5 V.

### What to buy

| Part | Qty | Where | Option to pick | Notes |
|---|:-:|---|---|---|
| ESP32-C6 SuperMini | 1 | [AliExpress](https://www.aliexpress.com/item/1005007676682081.html) | 1 pcs | USB-C, Wi-Fi 6, 4 MB flash, ceramic antenna |
| 4-channel BSS138 level shifter (HV/LV) | 1 | [AliExpress](https://www.aliexpress.com/item/1005013387936855.html) | 4 channel | 15.1 × 12.6 mm, 10 kΩ pull-ups on both sides. Only 2 channels are used |
| JST PA 2.0 mm 5-pin cable, single ended | 1 | [AliExpress](https://www.aliexpress.com/item/1005009104511411.html) | 5P, Single Ended, 20 cm | The plug is a PAP-05V-S housing and mates with CN-CNT |
| Heat-shrink tubing, 26–28 AWG hook-up wire | – | any | – | Silicone wire is easiest to route inside the AC |
| *Optional:* 470 µF 10 V electrolytic capacitor | 1 | any | – | Across 5V and GND at the ESP. Smooths Wi-Fi current peaks on the AC's 5 V supply |

You'll also need a soldering iron, a multimeter and a USB-C data cable for the first flash.

### The CN-CNT connector

CN-CNT is a UART at 9600 baud, 8 data bits, even parity, 1 stop bit, with 5 V logic. Pin 1 is on the left when you hold the plug with its lock tab towards you and the wires pointing down:

![CN-CNT pinout, lock tab towards you](images/cztacg1/connector.jpg)

That photo comes from the original DomiStyle project, and it labels RX and TX **from the ESP's side**. In the tables below, "AC TX" and "AC RX" are named from the **AC's** side, so pin 2 (RX in the photo) is the line the AC transmits on.

| Pin | Signal | Direction | My cable | Connect to |
|:-:|---|---|---|---|
| 1 | +5 V (keep the load under 250 mA) | AC → | **blue** | shifter **HV** (powers everything) |
| 2 | AC TX (the photo's RX) | AC → ESP | **green** | shifter **HV2** |
| 3 | AC RX (the photo's TX) | ESP → AC | **yellow** | shifter **HV1** |
| 4 | **+12 V** | AC → | **black** | **nothing**: cut it short and insulate it with heat-shrink |
| 5 | GND | – | **red** | shifter **GND** (HV side) |

**On my cable, red is GND and black is +12 V**, which is the opposite of what the colours suggest. These harnesses aren't colour-standardised, so yours may differ. Here's mine looking into the socket, which is the mirror image of the view above:

![My cable, looking into the socket](images/esp32-c6-cable-socket.jpg)

Go by position and by measurement (below), not by colour.

### ESP32-C6 SuperMini and level shifter pins

**ESP32-C6 SuperMini** (component side up, USB at the top):

| Left edge, top to bottom | Right edge, top to bottom |
|---|---|
| TX (GPIO16), RX (GPIO17), GPIO0, GPIO1, **GPIO2**, **GPIO3**, GPIO4, GPIO5, GPIO6, GPIO7 | **5V**, **GND**, **3V3**, GPIO20, GPIO19, GPIO18, GPIO15, GPIO14, GPIO9, GPIO8 |

I use GPIO2 and GPIO3 for the AC because they aren't strapping pins and the boot ROM doesn't print to them. The pins labelled TX/RX (GPIO16/17) carry the ROM boot messages at power-up, which would put junk on the AC bus. For reference: GPIO8 is the RGB LED, GPIO9 the BOOT button, GPIO15 the blue LED (on when high), and GPIO12/13 are USB.

**Level shifter** (component side up): one header reads `HV1 HV2 HV GND HV3 HV4`, the other `LV1 LV2 LV GND LV3 LV4`. The two GND pads are the same net.

### Wiring

| From | To | Wire | Purpose |
|---|---|---|---|
| CN-CNT pin 1 (+5 V) | shifter **HV** | cable, blue | 5 V supply |
| shifter **HV** | ESP **5V** | red | powers the ESP from the AC |
| CN-CNT pin 5 (GND) | shifter **GND** (HV side) | cable, red | ground |
| shifter **GND** (LV side) | ESP **GND** | black | ground |
| ESP **3V3** | shifter **LV** | orange | 3.3 V reference for the shifter |
| ESP **GPIO2** (TX) | shifter **LV1** | purple | ESP → AC |
| shifter **HV1** | CN-CNT pin 3 (AC RX) | cable, yellow | ESP → AC |
| CN-CNT pin 2 (AC TX) | shifter **HV2** | cable, green | AC → ESP |
| shifter **LV2** | ESP **GPIO3** (RX) | cyan | AC → ESP |
| CN-CNT pin 4 (+12 V) | – | cable, black | **not connected**: cut and insulate |

![Wiring diagram](images/esp32-c6-supermini-wiring.svg)

Keep the ESP-side wires short (5–8 cm). Put heat-shrink over every joint and over the whole shifter, and keep the ESP's antenna end (the end away from USB) clear of metal inside the AC.

### Before you connect anything: measure

Do these in order, and stop at the first one that doesn't match.

1. **Board side, unpowered.** ESP 5V to GND and 3V3 to GND must not be shorted (both should read well over 100 Ω). ESP GND should have continuity to both shifter GND pads.
2. **Board side, on USB only (not plugged into the AC).** ESP 3V3 ≈ 3.3 V, shifter HV ≈ 5 V, LV1 and LV2 ≈ 3.3 V, and HV1 and HV2 ≈ 5 V (pulled up through the shifter). Then unplug USB.
3. **Cable, unpowered.** Beep each loose wire end to the cavity it comes out of, and write down which colour sits in each position. Compare with the tables above.
4. **AC side, live.** Switch the AC's supply off, plug the cable into CN-CNT, keep the loose ends apart, switch the supply back on, and measure **at the loose ends only** with the black probe on pin 5:
   - pin 1 ≈ **+5 V**
   - pin 4 ≈ **+12 V**
   - pin 2 (AC TX) ≈ 5 V idle, flickering lower while the AC talks
   - pin 3 (AC RX) somewhere between 0 and 5 V, depending on the unit (it's an input)

   If +12 V shows up anywhere other than pin 4, or +5 V anywhere other than pin 1, **stop**: the plug is the other way round or the cable is wired differently. Switch the supply off again before you solder the cable to the shifter.

The CN-CNT pins are live whenever the AC has mains power, even when the unit is "off". Most indoor units have exposed mains terminals near the connector, so isolate the AC at the breaker before you reach inside.

### Power

The ESP runs from CN-CNT's 5 V pin. It draws about 80–120 mA on average, with short Wi-Fi peaks above 300 mA. If it resets or drops off Wi-Fi only when powered from the AC, lower the transmit power (the example config already uses `output_power: 10dB`) and add the optional 470 µF capacitor.

**Never connect USB while the board is plugged into the AC.** The SuperMini's 5V pin is the USB VBUS net, so your PC and the AC would feed each other. Do the first flash over USB with the AC disconnected; every update after that goes over Wi-Fi.

---

## 🖥️ Web UI and device name

The [ESP32-C6 example config](esp32-c6-supermini.yaml.example) turns on ESPHome's web server, so the device has its own page at `http://<hostname>.local/` (or its IP address):

* a **Power** switch (on brings back the last mode), the **Air conditioner** control (mode and target temperature), **Fan speed** and **Preset** dropdowns (the web page's climate control has no place for them; Home Assistant shows them in its climate card), the two swings, inside and outside temperature, **Power** in watts and **Energy today** in kWh
* the live log, streamed to your browser while the page is open. Nothing is stored on the device
* Wi-Fi signal, uptime, IP address and firmware version
* restart buttons and a firmware upload (OTA) form

The page asks for the `web_username` and `web_password` from `secrets.yaml`.

The stock UI draws a faint history graph behind every number, with its minimum and maximum as small stray numbers on the right; `web/hide-history-graphs.js` (loaded with `js_include`) turns that off. ESPHome only loads `js_include` when the UI comes from the internet, so the example uses `local: false`: your browser fetches the page code from oi.esphome.io, while the data, controls and log still come straight from the device. If you'd rather it work with no internet at all, set `local: true` and drop `js_include:`, and you get the graphs back.

### Setting the hostname

The `runtime_name` component adds two text fields, **Hostname** and **Friendly name**, to the web UI and to Home Assistant. Type a new name and press Enter: the device saves it to flash and restarts, then shows up under the new name on your network (DHCP, mDNS and the API). The name compiled into the firmware is only the default.

```yaml
external_components:
  - source:
      type: git
      url: https://github.com/JosephGarrone/ha-esphome-panasonic-ac
    components: [panasonic_ac, runtime_name]

runtime_name:
  hostname:
    name: "Hostname"
  friendly_name:          # optional
    name: "Friendly name"
```

A hostname is 1–31 characters of `a-z`, `0-9` and `-`, and can't start or end with `-`. Anything else is rejected and logged. It works with `name_add_mac_suffix: true` too: the MAC suffix is added to the name you set.

> After renaming, Home Assistant keeps the device (it's identified by its MAC address). See [Uploading to it after a rename](#uploading-to-it-after-a-rename) for updates.

---

## 📡 Updating over Wi-Fi

Once the boards are heatshrunk and the cable is plugged into the AC, I can't reach the USB port or the BOOT and RESET buttons any more. So the example config is set up so that every update after the first goes over Wi-Fi, and so that a bad update can't strand the device.

### How an update is kept safe

* **Two copies of the firmware.** The 4 MB flash holds two 1.75 MB firmware slots. An update is written to the slot that isn't running, and the device only switches to it once the whole image has arrived and checks out. If the upload is cut off, by Wi-Fi or by power, the old firmware keeps running.
* **New firmware runs on trial.** After an update the bootloader boots the new firmware as untested. It is only confirmed once **Wi-Fi is up and an API client (Home Assistant, or `esphome logs`) has stayed connected for 2 minutes**. That proves more than "it boots": the device is reachable from my network, and its API key, which is also the OTA key, is the one I have. If it crashes or resets before then, the bootloader goes back to the previous firmware.
* **Unconfirmed means rolled back.** Firmware still on trial after 30 minutes reboots, and the previous firmware comes back. Without Wi-Fi at all it reboots after 15 minutes (`wifi: reboot_timeout`, held off while a phone is on the fallback access point), with the same result. So an update with a wrong Wi-Fi password, a bad static IP or a broken API rolls itself back.
* **On Wi-Fi but unreachable.** If no API client connects for 6 hours (`api: reboot_timeout`), it reboots. That covers a confirmed firmware that sits on Wi-Fi but can't be reached, at the cost of a reboot if Home Assistant is down that long.
* **Safe mode for crash loops.** If confirmed firmware restarts 10 times in a row without getting confirmed, the next boot is safe mode for 15 minutes. See [Safe mode](#safe-mode) for what works there.
* **Fallback access point.** If the device can't join any network for 1 minute, it starts its own Wi-Fi network, **Panasonic AC setup** (password `wifi_password_fallback`), where I can pick a new network from my phone. It keeps trying the known networks in the background. A network picked there replaces the networks in the config until the next changed build.
* **Two ways to upload**, each with its own secret: the ESPHome dashboard or `esphome upload` (encrypted with the API key), and the upload form in the web UI (behind the web UI login).

The web UI and Home Assistant show a **Firmware state** sensor: `flashed over USB`, `on trial` or `confirmed`. The trial and roll back come from the **bootloader**, and an update over Wi-Fi never replaces the bootloader, so the first USB flash must be built from this config. If Firmware state ever shows `NO ROLLBACK`, the bootloader on the board can't roll back: flash it over USB again before it goes into the AC.

> **Updating while Home Assistant is down:** nothing confirms the update, so it rolls back after 30 minutes. Run `esphome logs esp32-c6-supermini.yaml --device <ip>` for 2 minutes after the upload instead; that connects to the API too.

> **Don't restart it or upload again while it's on trial.** The Restart button, or a rename from the web UI, during those first minutes undoes the update. Starting another upload confirms the trial firmware and writes over the previous good one, so wait for `confirmed` first.

> **Keep these blocks in your copy of the config:** `esphome: includes/on_boot`, `wifi:` (`reboot_timeout`, `ap:`), `captive_portal:`, `api:` (`encryption`), `ota:`, `safe_mode:`, `globals:`, `interval:` (`confirm_firmware`) and the `firmware_state` text sensor. CI only checks the example. Without `ota:` or `safe_mode:` ESPHome turns rollback off and confirms every firmware at boot; with the default `safe_mode:` any firmware that runs for a minute is confirmed, reachable or not.

### Build with the tested ESPHome version

This config is tested with the ESPHome version in [`requirements.txt`](requirements.txt), and it pulls the components from a tag (`ref: v2.7.1`), so a rebuild never picks up something new by accident. Build with that version (`pip install -r requirements.txt`). Before moving to a newer ESPHome, I flash it to a spare SuperMini on the bench and repeat the bench test there first: the sealed board keeps its bootloader from the first flash forever.

### secrets.yaml

```yaml
wifi_ssid: "MyNetwork"
wifi_password: "..."
wifi_password_fallback: "..."      # password of the "Panasonic AC setup" network, 8+ characters
api_encryption_key: "..."          # 32 random bytes, base64: openssl rand -base64 32
web_username: "admin"
web_password: "..."
```

Keep a copy of `secrets.yaml` somewhere safe, like a password manager. Home Assistant also keeps the API key once the device is added. **The API key matters most**: it's the only way in during safe mode.

Change the API key and the web password one at a time, so that if the new one is wrong the other still gets you in:

* **New API key:** upload through the web UI (the dashboard would try the new key on a device that still has the old one), then give Home Assistant the new key straight away, or the update won't be confirmed.
* **New web password:** upload with the dashboard or `esphome upload`.

### First flash (USB, on the bench)

1. With the board **not** connected to the AC, plug it into your PC over USB.
2. Copy `esp32-c6-supermini.yaml.example` to `esp32-c6-supermini.yaml`, and the `web/` folder next to it. Fill in `secrets.yaml`, and run `esphome run esp32-c6-supermini.yaml`.
3. If the device can't join your Wi-Fi, set the network over USB with [ESPHome Web](https://web.esphome.io) (Improv), or join **Panasonic AC setup** from your phone and pick the network there.
4. Add it to Home Assistant (below).

### Adding it to Home Assistant

1. With the device on your Wi-Fi, open Home Assistant: **Settings → Devices & services**. It normally shows up as a discovered **ESPHome** device; press **Add**. If it doesn't, press **Add integration → ESPHome** and enter its IP address (or `panasonic-ac.local`), port 6053.
2. When asked for the **encryption key**, paste `api_encryption_key` from `secrets.yaml`.
3. Pick an area. The climate entity, sensors and the **Firmware state** diagnostic sensor appear under the new device.
4. Within about 2 minutes, Firmware state reads `confirmed`.

If you use the ESPHome add-on (dashboard) in Home Assistant, you can build and upload from there too: copy your YAML and `secrets.yaml` into its config folder. Make sure the add-on's ESPHome version matches `requirements.txt`.

### Prove it on the bench before it goes into the AC

Steps 1 to 5 on USB power, with the board out of the AC. Watch the log with `esphome logs esp32-c6-supermini.yaml --device <ip>`: it replays the boot messages when it connects, which the web UI log doesn't.

1. **An update over Wi-Fi works, and the bootloader can roll back.** Change something harmless (for example `friendly_name`), then run `esphome upload esp32-c6-supermini.yaml --device <ip>`. It restarts, the log shows `Firmware state at boot: on trial`, and about 2 minutes after Home Assistant reconnects, `firmware confirmed`. `on trial` is the proof that the bootloader can roll back.
2. **The web UI upload works.** In the web UI, upload `.esphome/build/panasonic-ac/build/firmware.ota.bin` (the **ota** file, not `factory`). It restarts and gets confirmed again.
3. **An update that can't reach Wi-Fi rolls back.** Set `wifi_password` to something wrong, upload with the web UI, and put the right password back in `secrets.yaml` straight away. The device boots, can't connect, starts **Panasonic AC setup** after a minute, and reboots after 15 minutes. It comes back on your network with the previous firmware, and the log shows `OTA rollback detected!`.
4. **An interrupted upload is harmless.** Start an upload and pull the USB cable halfway. Plug it back in: the old firmware boots as if nothing happened.
5. **The fallback network works.** Turn off your Wi-Fi access point (or give the device a network that doesn't exist, as in step 3), join **Panasonic AC setup** from your phone, and pick your network on the page that opens.
6. **It updates on the AC's own power, where it will live.** Unplug USB, plug the board into CN-CNT, and put it where it will sit inside the AC, with the front panel back on. Do one upload each way (dashboard and web UI) and check both get confirmed. If the log ever shows `Last reset was due to brownout`, fit the capacitor and lower `output_power` before you go further.

Only once all six pass does it get heatshrunk.

### Moving it to a different Wi-Fi network

**While the old network still works** (the easy way): add the new network under `wifi: networks:` next to the old one and upload. The device uses whichever it can reach, so it moves over by itself when the old one goes away. Remove the old entry with a later update.

```yaml
wifi:
  networks:
    - ssid: !secret wifi_ssid
      password: !secret wifi_password
    - ssid: !secret wifi_ssid_new
      password: !secret wifi_password_new
```

Home Assistant has to reach it on the new network too, or updates there won't be confirmed.

**If the old network is already gone:** after a minute the device starts **Panasonic AC setup**. Join it from your phone (stand near the AC, the transmit power is turned down), pick the new network and enter its password. Then put the new network into `secrets.yaml` **before the next update**. ESPHome stores a network picked this way against the exact config and ESPHome version, so a changed build forgets it and goes back to the networks in the config. If you do forget, that update can't reach Wi-Fi and rolls back, to the build that remembers the network.

### Uploading to it after a rename

`esphome upload` and the ESPHome dashboard look the device up by the name in the YAML (`panasonic-ac.local`). If you renamed it from the web UI, either set `devicename` in the YAML to the new name or pass the address: `esphome upload esp32-c6-supermini.yaml --device <new-name>.local` (or its IP). The rename itself survives updates.

### Safe mode

Safe mode is a cut-down start: Wi-Fi, the fallback access point with its network picker, and the dashboard upload, for 15 minutes, then a normal reboot. In safe mode:

* only `esphome upload --device <ip>` (or `panasonic-ac.local`) works, and only with the **API key**. There's no web UI, no web upload, no Home Assistant and no log;
* the name is the one compiled in (`panasonic-ac`), not one set from the web UI.

To get into it, press **Restart in safe mode** in the web UI or Home Assistant. If you can't reach the device at all, switch the AC off at the isolator and on again 11 times in a row, each time within a minute or so: every boot that doesn't get confirmed counts towards the 10.

### If something goes wrong once it's in the AC

| What happened | What to do |
|---|---|
| Upload stopped halfway | Nothing. The old firmware is still running; upload again. |
| New firmware crashes on boot | Nothing. It rolls back on the next boot. |
| New firmware boots but can't be reached or confirmed | Wait up to 30 minutes. It reboots and rolls back. |
| Firmware that was fine keeps crashing | After 10 boots it starts in [safe mode](#safe-mode) for 15 minutes: upload a fix with the API key. |
| Wi-Fi network changed or gone | Join **Panasonic AC setup** from a phone and pick the new network. |
| Need to upload while it's on its fallback network | Join **Panasonic AC setup** from a laptop and run `esphome upload esp32-c6-supermini.yaml --device 192.168.4.1` (API key). The web UI isn't available there. |
| On Wi-Fi but can't be reached | It reboots after 6 hours without an API client; or switch the AC off and on at the isolator. |
| Forgot the API key | Copy it from Home Assistant, or upload through the web UI with the web login. |
| Forgot the web password | Upload with the API key from the ESPHome dashboard or `esphome upload`. |
| Lost the API key and the web password, or the network is gone and the fallback password is lost | USB: take it out of the AC. |
| Can't find it after a rename | Use its IP address, from your router or the web UI. |

---

## ✨ Features

* Control your AC locally via Home Assistant, MQTT or directly
* Instantly control the AC without any delay like in the Comfort Cloud app
* Receive live reports and state from the AC
* Uses the UART interface on the AC instead of the IR interface
* Provides a drop-in replacement for the Panasonic DNSK-P11 and the CZ-TACG1 wifi module
* Inside and outside temperature as standalone sensors
* Defrost status detection
* Climate action (Cooling/Heating/Idle) from the AC's real compressor state (CNT, opt-in)
* Auto Comfort preset (CNT)
* Commands are verified and resent until the AC reports them back (CNT)
* Power consumption monitoring (estimated by AC)
* Fallback to internal sensor if external temperature sensor fails
* Web UI with live state and live log, and a hostname you can change at run time
* Live temperature offset adjustment via Home Assistant sliders

---

## 🔌 Supported hardware

This library works with both the **CN-CNT** port and the **CN-WLAN** port. CN-WLAN is only available on newer units. Either port can be used on units that have both ports regardless of the usage of the other port (ie. it is possible to leave the DNSK-P11 connected to CN-WLAN and connect the ESP to CN-CNT).

Works on the ESP8266 but **ESP32 is preferred** for the multiple hardware serial ports.

### Reported working models

| Indoor unit | Outdoor unit | Port / `type` | Source |
| ----------- | ------------ | ------------- | ------ |
| CS-RZ18RKR  | CU-RZ18RKR   | CN-CNT / `cnt` | Mine: ESP32-C6 SuperMini, wired and configured as in the [build guide](#-build-guide-esp32-c6-supermini-on-cn-cnt), running since December 2026 |
| CS-E12QKEW  | multi-split  | CN-CNT / `cnt` | duczz (upstream maintainer) |
| CS-Z35CKEW  | CU-Z35CKE    | CN-CNT / `cnt` | [@mtm-scorpion in #2](https://github.com/duczz/ha-esphome-panasonic-ac/issues/2#issuecomment-7443298757) |
| CS-NZ25YKE-1 | –           | CN-CNT / `cnt` | [@niklas2233 in #7](https://github.com/duczz/ha-esphome-panasonic-ac/pull/7) (incl. 8/15 °C heating) |
| CS-Z35ZKEW  | CU-Z35ZKE    | CN-WLAN / `wlan` | [@jonasf21](https://github.com/jonasf21) |

This list is not exhaustive. If your model works (or doesn't), please open an issue.

Some CN-WLAN units answer the DNSK-P11 protocol slightly differently (header `0x3A`, packet types `0x90 …`, query responses longer than 125 bytes, handshake answers longer than 256 bytes, extra ping and telemetry packets). These answers are understood as well. They were found by [bl0ckstat/esphome-panasonic-ac](https://github.com/bl0ckstat/esphome-panasonic-ac) on CS-RU12YKA, CS-RU18YKA and CS-RU24YKA units.

---

## 📦 Requirements

* ESP32 (or ESP8266) ([supported by ESPHome](https://esphome.io/#devices)), tested with ESP32-C3-DevKitM-1 on CN-CNT. The [build guide](#-build-guide-esp32-c6-supermini-on-cn-cnt) uses an ESP32-C6 SuperMini
* 5V to 3.3V bi-directional Logic Converter (minimum 2 channels, available as pre-soldered prototyping boards)
* Female-Female Jumper cables
* Soldering iron
* Wires to solder from Logic converter to ESP
* Heat shrink
* **ESPHome 2026.4.0 or newer**
* **Home Assistant 2026.4.0 or newer**

---

## 🚀 Software installation

This software installation guide assumes some familiarity with ESPHome.

* Pull this repository or copy the `ac.yaml.example` from the root folder
* Rename the `ac.yaml.example` to `ac.yaml`
* Uncomment the `type` field depending on which AC protocol you want to use
* Adjust the `ac.yaml` to your needs
* Connect your ESP
* Run `esphome ac.yaml run` and choose your serial port (or do this via the Home Assistant UI)
* If you see the handshake messages being sent (DNSK-P11) or polling requests being sent (CZ-TACG1) in the log you are good to go
* Disconnect the ESP and continue with hardware installation

### Using as external component

Add this to your ESPHome YAML:

```yaml
external_components:
  - source:
      type: git
      url: https://github.com/JosephGarrone/ha-esphome-panasonic-ac
    components: [panasonic_ac]
```

### Clearing the ESPHome cache

ESPHome caches external components aggressively. After switching to this fork (or after updates), clear the cache before compiling: click **Clean Build Files** in the ESPHome dashboard (three-dot menu on your device).

If your build completes in under 15 seconds, the cache was NOT cleared.

Alternatively, add `refresh: always` to the `external_components` entry (on the same level as `source:` and `components:`, see `ac.yaml.example`) so ESPHome fetches the latest version on every build. Remove it again after the first successful build.

---

## ⚙️ Configuration

### All options

| Option | Type | Availability | Description |
|--------|------|:------------:|-------------|
| `type` | string | **required** | `cnt` (CZ-TACG1) or `wlan` (DNSK-P11) |
| `name` | string | **required** | Entity name in Home Assistant |
| `horizontal_swing_select` | Select | CNT + WLAN | Manual horizontal swing position (auto, left, left_center, center, right_center, right) |
| `vertical_swing_select` | Select | CNT + WLAN | Manual vertical swing position (swing, auto, up, up_center, center, down_center, down) |
| `outside_temperature` | Sensor | CNT + WLAN | Outside temperature as reported by the AC |
| `inside_temperature` | Sensor | CNT + WLAN | Inside temperature from the AC's internal sensor, as standalone entity |
| `nanoex_switch` | Switch | CNT + WLAN | Toggle Panasonic nanoeX air purification. **nanoe-G is not supported** — the CN-CNT protocol does not expose it (see [nanoe-G note](#nanoe-g)) |
| `eco_switch` | Switch | CNT only | Toggle energy-saving mode (simple power reduction) |
| `econavi_switch` | Switch | CNT only | Toggle Econavi (sensor-based activity detection that auto-adjusts power) |
| `mild_dry_switch` | Switch | CNT only | Toggle mild dry cooling (reduced dehumidification) |
| `heat_8_15_switch` | Switch | CNT only | Toggle 8/15 °C heating (frost protection). The AC runs it as Heat + fan 5 + a setpoint below 16 °C. On: Heat, fan 5, 15 °C (keeps a setpoint already below 16 °C). Off: 16 °C, fan Automatic. Also lowers the thermostat minimum to 8 °C; a setpoint below 16 °C in Heat enters 8/15 (8–15 °C in half degrees, 15.5 °C becomes 15 °C), in other modes it is raised to 16 °C. While 8/15 is on, the fan runs at its maximum speed and is as loud as fan `5`, also when an automation enters 8/15 by setting e.g. 14 °C in Heat. Fan and preset changes are reverted (with a log line at `DEBUG`). With `current_temperature_offset` the setpoint shown in Home Assistant decides, so 16 °C never enters 8/15; the AC itself still only accepts 8–15 °C in 8/15 and at least 16 °C otherwise, so the shown setpoint can move to the nearest possible value. Only for units with 8/15 °C heating (check your remote or manual); on other units the AC likely stays at 16 °C while the entity shows the lower setpoint |
| `current_power_consumption` | Sensor | CNT only | Estimated power consumption in watts |
| `defrost_sensor` | Binary Sensor | CNT + WLAN | Reports `on` when the AC is in defrost mode |
| `current_temperature_offset` | int | CNT + WLAN | Fixed offset for inside temperature (-15 to +15) |
| `outside_temperature_offset` | int | CNT + WLAN | Fixed offset for outside temperature (-15 to +15) |
| `current_temperature_offset_number` | Number | CNT + WLAN | Exposes a slider to Home Assistant to dynamically change the inside temperature offset. The value is kept across restarts |
| `outside_temperature_offset_number` | Number | CNT + WLAN | Exposes a slider to Home Assistant to dynamically change the outside temperature offset. The value is kept across restarts |
| `current_temperature_sensor` | Sensor ID | CNT only | Use an external sensor for current temperature instead of the AC's internal sensor (see [details](#using-an-external-temperature-sensor)) |
| `compressor_action` | bool | CNT only | Derive the climate action (Cooling/Heating/Idle) from the AC's real compressor state instead of the temperature heuristic. Default `false`. Falls back automatically if the AC model reports an unexpected value. During a defrost cycle the action is reported as `Idle`, since the unit is not conditioning the room |
| `raw_response` | Text Sensor | CNT only | The last poll response as hex (without header, length and checksum), for decoding bytes that aren't understood yet. Diagnostic entity |
| `log_unknown_bytes` | bool | CNT only | Log at `INFO` every time a byte the component does not decode changes, e.g. `Unknown byte 13 changed: 2D -> 31`. Default `false`. See [Helping decode the protocol](#helping-decode-the-protocol-cnt) |
| `command_retries` | int | CNT only | How often a command is resent if the AC does not report it back (0 to 10, default `5`). `0` disables the verification and sends every command exactly once (see [details](#command-verification-cnt)) |
| `command_confirm_delay` | time | CNT only | Delay before the extra poll that verifies a command, repeated up to 5 times while the AC does not answer (`250ms` to `5s`, default `1s`) |

> **Eco vs. Econavi:** Eco is a simple power reduction mode. Econavi is Panasonic's smart sensor feature that detects room activity (human presence, sunlight) and auto-adjusts power accordingly. They are independent features.

> <a name="nanoe-g"></a>**nanoe-G is not supported on CZ-TACG1 (CNT):** The CN-CNT serial protocol does not transmit the nanoe-G state — pressing the nanoe-G button on the IR remote produces no change in the UART data stream. It may be accessible via the DNSK-P11 WLAN protocol (CN-WLAN) since the Comfort Cloud API includes a dedicated NanoeMode field, but this is unconfirmed and not implemented.

> **Enabling unsupported features can lead to undefined behavior. Check your remote or manual first.**

> **`current_power_consumption` is an estimated value by the AC, not a measured value.** It covers the whole split system (indoor + outdoor unit) — it stays non-zero when only the indoor fan runs.

> **Multi-split systems:** If several indoor units share a single outdoor unit, the adapters may all report the same value instead of a per-indoor-unit share (measured on one 1 outdoor + 3 indoor unit setup: with only one indoor unit cooling, all three sensors showed the same power curve). Use the sensor of **one** indoor unit per outdoor unit and do not add them up (or any kWh values derived from them) — that would count the same energy several times. With separate single-split systems (one outdoor unit each), summing is correct.

### Entities and supported values

These are the exact values the component registers. Use these strings verbatim in automations, scripts and template selects — Home Assistant matches them literally.

| | Supported values |
|---|---|
| **Modes** | `off`, `heat_cool`, `cool`, `heat`, `fan_only`, `dry` |
| **Fan modes** (custom) | `Automatic`, `1`, `2`, `3`, `4`, `5` |
| **Presets** (custom) | `Normal`, `Powerful`, `Quiet`, `Auto Comfort` |
| **Swing modes** | `off`, `both`, `vertical`, `horizontal` |
| **Vertical swing select** | `swing`, `auto`, `up`, `up_center`, `center`, `down_center`, `down` |
| **Horizontal swing select** | `auto`, `left`, `left_center`, `center`, `right_center`, `right` |
| **Target temperature** | 16 – 30 °C in steps of 0.5 °C. With `heat_8_15_switch`: 8 – 15 °C in Heat (8/15 °C heating, fan forced to `5`), 15.5 °C becomes 15 °C |

Fan modes and presets are *custom* values, so in a lambda they come back as a `StringRef`:

```cpp
auto fan_mode = id(my_ac).get_custom_fan_mode();
if (!fan_mode.empty() && fan_mode == "Automatic") { /* ... */ }
```

The two swing selects are separate entities from the climate `swing_mode`: the selects set a fixed louver position, while `swing_mode` reports `vertical` / `horizontal` / `both` whenever the corresponding select is on `auto`.

> **Update rate:** CZ-TACG1 (`type: cnt`) polls the AC every **5 seconds**, DNSK-P11 (`type: wlan`) every **30 seconds**. State changes made on the IR remote therefore show up noticeably faster on CNT. Commands you send are transmitted immediately on both. After a command, CNT polls again after `command_confirm_delay` to verify it.

### Example configuration

```yaml
climate:
  - platform: panasonic_ac
    type: cnt
    name: "Living Room AC"
    horizontal_swing_select:
      name: "Horizontal Swing"
    vertical_swing_select:
      name: "Vertical Swing"
    outside_temperature:
      name: "Outside Temperature"
    inside_temperature:
      name: "Inside Temperature"
    nanoex_switch:
      name: "NanoeX"
    econavi_switch:
      name: "Econavi"
    current_power_consumption:
      name: "Power Consumption"
    defrost_sensor:
      name: "Defrost"
    compressor_action: true
    current_temperature_offset: 0
    outside_temperature_offset: 0
    current_temperature_offset_number:
      name: "Inside Temperature Offset"
    outside_temperature_offset_number:
      name: "Outside Temperature Offset"
```

### Daily energy consumption (kWh)

The component reports **instantaneous power in watts only**. To get a kWh value for Home Assistant's Energy dashboard, stack ESPHome's standard [`total_daily_energy`](https://esphome.io/components/sensor/total_daily_energy.html) platform on top of the power sensor. Two things are required: give `current_power_consumption` an `id`, and have a `time:` source in your config (the counter resets at local midnight).

```yaml
climate:
  - platform: panasonic_ac
    type: cnt
    # ... rest of your config
    current_power_consumption:
      id: ac_power          # required so total_daily_energy can reference it
      name: "Power Consumption"

sensor:
  - platform: total_daily_energy
    name: "Total Daily Energy"
    power_id: ac_power
    unit_of_measurement: kWh
    device_class: energy
    filters:
      - multiply: 0.001     # W -> kW, so the daily total comes out in kWh

time:
  - platform: homeassistant
    id: homeassistant_time
```

You do not need to set `unit_of_measurement`, `accuracy_decimals`, `device_class` or `state_class` on `current_power_consumption` — the component already declares them (`W`, `0`, `power`, `measurement`).

Since the kWh value is derived from the estimated power reading, it inherits both caveats above: it is an estimate, not a meter reading, and on multi-split systems the indoor units may all report the same value, so use only one of them per outdoor unit.

### Temperature offsets

The AC's internal sensors may not reflect the actual room temperature. You can define a fixed offset for both inside and outside temperature. The offset is applied to both reported values and target temperature commands:
- Reported temperature = AC reading + offset
- Target sent to AC = user target - offset

**You have two options for configuring offsets:**
1. **Static (Fixed) Offset:** Use `current_temperature_offset: 2`. This bakes the offset into the firmware.
2. **Dynamic (Slider) Offset:** Use `current_temperature_offset_number`. This creates a slider in Home Assistant to change the offset live, without recompiling.

*Note: You do not need to use both. If you only want the slider, you can delete the static `current_temperature_offset` from your YAML. If you use both, the static value is the slider's starting value until you move the slider for the first time; after that the slider's value is kept across restarts.*

| Situation | Example | Offset |
|-----------|---------|--------|
| Room is warmer than AC reports | Actual 23°, AC reads 20° | `+3` |
| Room is cooler than AC reports | Actual 20°, AC reads 22° | `-2` |

#### Using an external temperature sensor

With `current_temperature_sensor` (CNT only) the climate entity uses any other Home Assistant / ESPHome sensor as its current temperature instead of the AC's internal one. The component falls back to the AC's internal reading whenever the external sensor is **not usable**, which means any of:

* no external sensor is configured,
* the sensor has not published a value yet (this is the normal state right after boot),
* its value is `NaN` (typical for an unavailable sensor).

To use a sensor that lives in Home Assistant, first pull it into ESPHome with `platform: homeassistant` and give it an `id`. Then pass that **`id`** (not the HA `entity_id`) to `current_temperature_sensor`:

```yaml
api:                      # required, the ESP subscribes to the HA sensor through the API

sensor:
  - platform: homeassistant
    id: ha_room_temp
    entity_id: sensor.living_room_temperature   # replace with your HA sensor

climate:
  - platform: panasonic_ac
    type: cnt
    name: "Panasonic AC"
    current_temperature_sensor: ha_room_temp    # the id from above, not the entity_id
```

* Writing the `entity_id` (e.g. `sensor.living_room_temperature`) directly into `current_temperature_sensor` fails the config check, because IDs cannot contain a `.`.
* If the temperature is an attribute of another entity (e.g. a `climate.*` entity) instead of its main state, add `attribute: current_temperature` to the `homeassistant` sensor block.
* `homeassistant` sensors are internal by default, so the sensor is not published back to Home Assistant and you do not need `internal: true`.

> **The offset is applied to the external sensor too.** `current_temperature_offset` is added on top of whatever value the external sensor reports, not only to the AC's internal reading. If you already use a calibrated external sensor, leave the offset at `0` — otherwise you shift an already correct value a second time.

#### Implausible readings are discarded

A temperature sensor that never updates is usually being filtered, not stuck. Two independent filters can cause this:

* **Unsupported by the unit** — the AC sends the placeholder `0x80` for a sensor it does not have. The value is skipped and `... temperature is not supported` is logged at `VERBOSE`. Not all models report an outside temperature.
* **Implausible value** — anything above 100 °C after the offset is discarded with a `Received out of range ...` warning, so the entity keeps its last good value instead of publishing nonsense.

If a temperature looks frozen, set `logger: level: VERBOSE` and check which of the two messages appears.

### Command verification (CNT)

A command only counts as done when the AC reports the requested state. The component compares the state the AC reports with the command it sent (mode, target temperature, fan, swing, preset, nanoeX, Econavi, Eco and mild dry) and resends the command if the AC still reports the old state.

| Log message | Level | Meaning |
|---|---|---|
| `AC did not apply last command, resending (1/5)` | `WARN` | The AC still reports the old state, the command is sent again |
| `Command confirmed after 1 resend(s)` | `INFO` | The AC reports the requested state after a resend |
| `AC did not apply last command after 5 resend(s), giving up` | `ERROR` | All resends were used up, the state reported by the AC is kept |
| `AC state changed externally while a command was pending, dropping retry` | `INFO` | The AC reports neither the old nor the requested state, for example because the IR remote was used. The retry is dropped so it never overrides that change |
| `AC did not answer for too long, dropping last command` | `ERROR` | The command could not be verified within 5 minutes, it is not sent again |

If a single setting always ends in `giving up`, the AC probably does not support it.

While a command is unconfirmed, the swing selects and the switches keep showing the requested state. Set `command_retries: 0` to turn all of this off.

Verified on a Panasonic CS-Z50UFEAW (outdoor unit CU-Z50UBEA) with fan, vertical swing, nanoeX and preset changes. Other models may report some settings differently.

### 8/15 °C heating (CNT)

Some Panasonic model ranges can heat to 8–15 °C to keep a room frost-free (check your remote or manual for an 8/15 button). On the CN-CNT bus this is not a separate setting: the AC runs it as Heat + fan `5` + a setpoint below 16 °C. Only enable it on units that have it.

```yaml
climate:
  - platform: panasonic_ac
    type: cnt
    heat_8_15_switch:
      name: "Heat 8-15"
```

There are two ways to use it in Home Assistant, from the dashboard or in any automation:

- **Turn on the switch:** Heat, fan `5`, 15 °C. Turning it off goes back to 16 °C and fan Automatic.
- **Set a target temperature below 16 °C in Heat**, e.g. with `climate.set_temperature`. The thermostat goes down to 8 °C in steps of 0.5 °C, and 15.5 °C becomes 15 °C.

> [!WARNING]
> - **The fan runs at its maximum speed** while 8/15 is on and is as loud as fan `5`.
> - **A setpoint below 16 °C in Heat always enters 8/15**, also when an automation sets it. With the switch configured, an automation that sets e.g. 14 °C at night turns the fan to maximum.

While 8/15 is on, fan and preset changes are reverted (logged at `DEBUG`). In other modes a setpoint below 16 °C is raised to 16 °C. The switch also follows 8/15 set with the IR remote. Verified on a Panasonic CS-NZ25YKE-1.

### Helping decode the protocol (CNT)

The CN-CNT poll response is 35 bytes long, and only part of it is understood. Bytes 8, 9, 11, 13, 15–17, 24, 25, 27 and 31–33 (counting the header as byte 0) are not decoded yet. Bytes 20, 23 and 26 read FF and look like separators between groups of sensor values. To help work out what they are:

```yaml
climate:
  - platform: panasonic_ac
    type: cnt
    raw_response:
      name: "Raw response"
    log_unknown_bytes: true
```

Then open the device's web UI, keep the log open and change one thing at a time on the IR remote (timer, filter reset, powerful, a big setpoint change, and so on). Each line like `Unknown byte 13 changed: 2D -> 31` tells you which byte followed which change. If you find something, please open an issue with the log. The byte-by-byte status and the best guesses are in [docs/protocol-cnt.md](docs/protocol-cnt.md).

### Troubleshooting: a valid checksum doesn't prove a connection

A floating RX pin can pick up the ESP's own TX and hand it back cleanly enough to pass the checksum, so the log shows "received" packets and fake state with nothing connected ([DomiStyle#195](https://github.com/DomiStyle/esphome-panasonic-ac/issues/195)). The component ignores an exact echo of its own request, but if the state looks wrong, check that the GPIO numbers in your config are the ones printed next to the pins on your ESP module, not labels on a carrier board.

---

## 🔧 Hardware installation

[Hardware installation for DNSK-P11](README.DNSKP11.md)

[Hardware installation for CZ-TACG1](README.CZTACG1.md)

---

[esphome-badge]: https://img.shields.io/badge/ESPHome-2026.4%2B-000000?style=for-the-badge&logo=esphome
[esphome-url]: https://esphome.io/
[ha-badge]: https://img.shields.io/badge/Home%20Assistant-2026.4%2B-blue?style=for-the-badge&logo=home-assistant
[ha-url]: https://www.home-assistant.io/
