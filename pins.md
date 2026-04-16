# 📌 Pin Reference — Wemos D1 Mini

## Pins Used In This Project

| Pin | GPIO | Physical Location | Function |
|-----|------|------------------|---------|
| D2 | GPIO4 | 5th pin down (Left) | MOSFET Enable |
| D3 | GPIO0 | 6th pin down (Left) | PWM Fan Speed |
| D4 | GPIO2 | 7th pin down (Left) | Switch Position I (Auto) |
| D5 | GPIO14 | 8th pin down (Left) | Switch Position II (Boost) |
| D6 | GPIO12 | 9th pin down (Left) | DS18B20 Temp Sensor |
| D7 | GPIO13 | 10th pin down (Left) | Fan Tach (RPM) |
| GND | GND | 4th pin down (Left) | Common ground for switch |

---

## All Pins — Usability Guide

| Pin | Usable | Notes |
|-----|--------|-------|
| D0 | ⚠️ Avoid | Connected to RST. Causes issues with deep sleep, can prevent flashing |
| D1 | ✅ Free | Often used for I2C SCL. Good general purpose |
| D2 | ✅ In use | Often used for I2C SDA. Good general purpose — **MOSFET** |
| D3 | ⚠️ Caution | Must be HIGH on boot or device enters flash mode. Avoid as input. Fine as PWM output — **PWM** |
| D4 | ⚠️ Caution | Onboard LED. Must be HIGH on boot. Causes LED flicker when used as input — **Switch Auto** |
| D5 | ✅ In use | Good general purpose — **Switch Boost** |
| D6 | ✅ In use | Good general purpose — **Temp Sensor** |
| D7 | ✅ In use | Good general purpose — **Fan Tach** |
| D8 | ⚠️ Avoid as input | Must be LOW on boot. Avoid as input with pull-up or device won't boot |
| RX | ⚠️ Caution | Serial receive. Usable but avoid if serial logging is enabled |
| TX | ⚠️ Caution | Serial transmit. Usable but avoid if serial logging is enabled |
| A0 | ✅ Free | Analogue input only. 0–3.3v range. Useful for voltage sensing |

---

## What "Must be HIGH/LOW on boot" means

The ESP8266 checks the state of certain pins at the moment it powers up to decide what mode to start in:

- **D3 and D4 must be HIGH** — if pulled LOW at boot, the chip enters flash programming mode and your ESPHome config won't run
- **D8 must be LOW** — if pulled HIGH at boot, the chip won't start correctly

This only matters for the brief milliseconds during power-on. For output pins (like D3 for PWM) it's not an issue as ESPHome controls the pin state. For input pins connected to switches, there's a small risk if a switch happens to be in the wrong position exactly at power-on.

> ℹ️ In this project D4 is used as a switch input. The 50ms debounce delay in ESPHome doesn't protect against boot-time issues, but in practice the risk is minimal as the boot window is only a few milliseconds.

---

## Free Pins

| Pin | Notes |
|-----|-------|
| D1 | Fully free, good general purpose |
| A0 | Analogue input only |

If you need more GPIO, consider upgrading to an **ESP32-based board** (e.g. Wemos D1 Mini ESP32) which has significantly more unrestricted pins in the same form factor.
