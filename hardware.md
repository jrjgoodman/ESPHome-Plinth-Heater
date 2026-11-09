# 🔧 Hardware (v2 custom PCB)

The v2 controller is a custom 2-layer PCB, 100 x 35 mm, built around an **ESP32-S3-MINI-1-N8**. Design files are in [`pcb/`](pcb/). The v1 perfboard build (Wemos D1 Mini) is kept in [`legacy/`](legacy/).

## What changed from v1

| Item | v1 (D1 Mini perfboard) | v2 (custom PCB) |
|------|------------------------|-----------------|
| MCU | Wemos D1 Mini, ESP8266 | ESP32-S3-MINI-1-N8, reflowed by JLCPCB |
| PWM | Software PWM, 20 kHz | Hardware LEDC PWM, 25 kHz (Intel spec) |
| Temperature | 1 x DS18B20 | 2 x DS18B20 on one bus: **feed** and **return** |
| Fan connectors | Right-angle pin headers | 3 x right-angle 4-pin headers, plugs go in from the board edge |
| Tach | 1 fan only | All 3 fans, hardware pulse counter |
| Fan power switch | Low side IRLZ44N (switches fan GND) | High side P-MOSFET (switches +12 V, fan GND stays solid) |
| Power | 12 V for fans + separate USB for the D1 Mini | One 12 V input. On-board 3.3 V buck |
| Flashing | Micro USB on D1 Mini | USB-C on the board (ESP32-S3 native USB) |

## Block diagram

```
12V IN (J1) ── D1 ──┬── +12V ── Q3 (P-FET high side) ── FAN_12V ── J3 / J4 / J5 pin 2
                    │                 ▲
                    │           Q2 ◄── IO4 (fan enable)
                    └── D2 ──┐
USB-C VBUS (J2) ── D3 ───────┴── VBUCK ── U1 TPS62933P buck ── +3V3 ── U3 ESP32-S3-MINI-1

IO2 ── Q1 (open drain) ── FAN_PWM ── J3 / J4 / J5 pin 4
IO5 / IO6 / IO7 ◄── 10k pull-up ── TACH1/2/3 ── J3 / J4 / J5 pin 3
IO1 ◄── 4.7k pull-up ── 1-Wire ── J6 (TEMP1) + J7 (TEMP2)
IO8 / IO9 ◄── J8 (O / I / II switch)
```

- With USB only, the ESP32 runs (for flashing and logs). D2 stops USB power going to the fans
- With 12 V, everything runs. D3 stops 12 V going back into the USB port

## Connectors

### J1: 12 V input (5.08 mm screw terminal)

| Pin | Signal |
|-----|--------|
| 1 | +12 V |
| 2 | GND |

### J3, J4, J5: fans (Intel 4-wire PWM spec rev 1.2)

| Pin | Signal | Note |
|-----|--------|------|
| 1 | GND | |
| 2 | +12 V (switched) | Via Q3. Off when the fan entity is off |
| 3 | Sense (tach) | Open collector, 2 pulses per rev. 10k pull-up to 3.3 V |
| 4 | Control (PWM) | 25 kHz, open drain via Q1 |

- Right-angle 2.54 mm pin headers, same idea as v1: the plug goes in from the bottom edge, so the board stays thin
- **Not keyed.** Pin 1 (GND) is the square pad, at the **right** end of each header. Match the black (GND) wire to pin 1
- Molex makes no right-angle version of the keyed 47053-1000 header (per an EEVblog forum thread), so a keyed right-angle option was not used
- A 3-pin fan plug also fits on pins 1 to 3 (no PWM speed control)

### J6 (TEMP1), J7 (TEMP2): DS18B20 (JST XH 3-pin, side entry)

| Pin | Signal |
|-----|--------|
| 1 | GND |
| 2 | DQ (1-Wire data) |
| 3 | +3.3 V |

- Both probes share one 1-Wire bus, so it makes no difference which probe goes in TEMP1 or TEMP2. ESPHome tells feed and return apart by each probe's address (`feed_addr`, `return_addr`)
- One 4.7k pull-up (R15) is on the board, so **do not** use probe modules that have their own resistor
- DS18B20 supply range is 3.0 to 5.5 V, so 3.3 V is fine
- You need XH crimp plugs on the probe wires (or swap J6/J7 for a different 3-pin connector in KiCad)

### J8: 3-position switch (JST XH 3-pin, side entry)

| Pin | Signal |
|-----|--------|
| 1 | GND (switch common) |
| 2 | Position I (Auto) |
| 3 | Position II (Boost) |

| Switch | Pin 2 | Pin 3 | Result |
|--------|-------|-------|--------|
| O | open | open | Fan off |
| I | GND | open | Temperature controlled |
| II | open | GND | Full speed (unless Child Mode is on) |

### J2: USB-C

Flashing, logs and power for the ESP32 only. 5.1k CC resistors, so a USB-C charger or PC port gives 5 V.

## Bill of materials

Full list with designators: [`pcb/jlcpcb/BOM-JLCPCB.csv`](pcb/jlcpcb/BOM-JLCPCB.csv).

| Ref | Part | LCSC |
|-----|------|------|
| U3 | ESP32-S3-MINI-1-N8 | C2913206 |
| U1 | TPS62933PDRLR buck, 3.8 to 30 V in | C5219254 |
| L1 | Sunlord SWPA4030S4R7MT 4.7 uH, Isat 3.2 A | C57269 |
| U2 | USBLC6-2SC6 USB ESD | C7519 |
| Q1, Q2 | AO3400A N-MOSFET | C20917 |
| Q3 | AO3407A P-MOSFET, -30 V, VGS ±20 V | C2890112 |
| D1, D2, D3 | SS34 Schottky 40 V 3 A | C8678 |
| J1 | KF301-5.0-2P screw terminal | C474881 |
| J2 | HRO TYPE-C-31-M-12 | C165948 |
| J3, J4, J5 | XFCN PZ254R-11-04P, 1x4 right-angle 2.54 mm header | C492412 |
| J6, J7, J8 | JST S3B-XH-A (side entry) | C157928 |
| SW1, SW2 | XKB TS-1187A tactile | C318884 |

## Design notes

- **Buck values** follow TI's TPS62933 datasheet table 10-2 for 3.3 V at 500 kHz: L 4.7 uH, R top 31.3k (31.6k used, gives 3.33 V), R bottom 10k, Cout 40 uF typical (2 x 22 uF). RT and EN are left open (500 kHz, always on). PG is unused
- **Q3 gate**: pulled to +12 V by R9, pulled to GND by Q2. VGS on = -12 V, inside the AO3407A ±20 V limit
- **Q1 PWM**: the Intel spec says pin 4 is pulled up inside the fan to 3.3 V or 5 V (max 5.25 V open circuit). An open drain driver means the ESP32 pin never sees the fan's pull-up voltage. Q1 inverts the signal, so the YAML sets `inverted: true`
- **Boot state**: all MOSFET gates have pull resistors, so fans stay off while the ESP32 boots
- **Antenna**: module antenna sits at the right-hand short edge. The footprint has a copper keepout for the antenna area
- **All plugs enter from the bottom edge** (fans, sensors, switch). 12 V terminal and USB-C are on the top edge
- **No mounting holes**, to keep it small. Mount it in a 3D printed holder or with double sided foam tape

## ⚠️ Check before you order

- **Footprint for U3**: the KiCad 7 library links its `ESP32-S3-MINI-1` symbol to the `RF_Module:ESP32-S2-MINI-1` footprint (the footprint description cites the S3-MINI-1 datasheet). Compare it with the land pattern in the [ESP32-S3-MINI-1 datasheet](https://documentation.espressif.com/esp32-s3-mini-1_mini-1u_datasheet_en.pdf) before you order
- **The board is placed but not routed yet.** See [`pcb/README.md`](pcb/README.md)
- **JLCPCB rotations**: check the placement preview on the order page. Some parts need a rotation correction
- **Stock and price**: not checked. Check each LCSC number when you order
- **AO3407A / AO3400A pinout** (1 G, 2 S, 3 D) matches the KiCad symbols used. Confirm against the datasheet of the exact brand JLCPCB supplies
