# 📌 Pin Reference (v2, ESP32-S3-MINI-1)

These must match the `substitutions:` block in `kitchen-plinth-heater.yaml` and the netlist in `pcb/tools/gen_schematic.py`.

| GPIO | Module pin | Net | Function |
|------|-----------|-----|----------|
| IO0 | 4 | BOOT | BOOT button (strapping pin, hold low at reset for download mode) |
| IO1 | 5 | ONEWIRE | DS18B20 feed + return (4.7k pull-up) |
| IO2 | 6 | PWM_GPIO | Fan PWM via Q1 (inverted) |
| IO4 | 8 | FANEN_GPIO | Fan +12 V enable via Q2/Q3 |
| IO5 | 9 | TACH1 | Fan 1 tach (10k pull-up) |
| IO6 | 10 | TACH2 | Fan 2 tach (10k pull-up) |
| IO7 | 11 | TACH3 | Fan 3 tach (10k pull-up) |
| IO8 | 12 | SW_AUTO | Switch position I (internal pull-up) |
| IO9 | 13 | SW_BOOST | Switch position II (internal pull-up) |
| IO10 | 14 | LED | Status LED (on when fan is on) |
| IO19 | 23 | USB_DN | USB D- |
| IO20 | 24 | USB_DP | USB D+ |
| EN | 45 | EN | 10k pull-up + 1 uF, RESET button |

Module pin numbers are from table 3-1 of the [ESP32-S3-MINI-1 datasheet](https://documentation.espressif.com/esp32-s3-mini-1_mini-1u_datasheet_en.pdf).

## Pins avoided

| GPIO | Reason |
|------|--------|
| IO0, IO3, IO45, IO46 | Strapping pins (datasheet). IO0 is only used for the BOOT button |
| IO19, IO20 | Native USB |
| IO26 | Connected to PSRAM on the -N4R2 module variant (not free if you swap modules) |
| TXD0, RXD0 | UART0, left free for debug |

## Free pins for later

IO11 to IO18, IO21, IO33 to IO42, IO47, IO48 are not connected.

## v1 (D1 Mini)

The old pin map is in the git history and in [`legacy/kitchen-plinth-heater-d1mini.yaml`](legacy/kitchen-plinth-heater-d1mini.yaml).
