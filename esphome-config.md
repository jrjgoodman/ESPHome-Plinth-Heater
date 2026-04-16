# ⚙️ ESPHome Configuration

## Overview

The full YAML is in `kitchen-plinth-heater.yaml`. This page explains each section so you understand what it does and how to customise it.

---

## Substitutions

```yaml
substitutions:
  name: "Plinth Heater"
  dallas_addr: "0xe53c01f095410528"
```

Change `dallas_addr` to match your DS18B20 sensor. To find your sensor's address, flash the device without an address first — ESPHome will log the address it finds on the one-wire bus. Copy it in here and reflash.

---

## Boot Sequence

```yaml
on_boot:
  priority: -100
  then:
    - delay: 2s
    - lambda: |-
        if (!id(sw_auto).state && !id(sw_boost).state) {
          // Switch at O - fan off
        } else if (id(sw_boost).state && !id(child_mode).state) {
          // Switch at II - full speed
        } else if (id(sw_auto).state) {
          // Switch at I - cancel manual mode, let temp loop take over
        }
```

`priority: -100` means this runs after everything else has initialised and flash state has been restored. The 2 second delay gives the switch binary sensors time to settle. It reads the physical switch position and sets the correct initial fan state — so the device always boots into the right mode regardless of what was saved in flash.

---

## Sliders (Numbers)

### Set Temp
The temperature threshold at which the fan turns on in auto mode. Default 35°C. Adjust based on your heat pump's flow temperature range — typically 25–45°C for weather-compensated systems.

### Set Speed
The fixed speed the fan runs at in auto mode, as a percentage (1–100%). Default 40% for quiet operation. Increase if you need more heat output.

Both values are **restored from flash on reboot** so your settings survive power cuts.

---

## Switches

### Fan Power (MOSFET)
An internal GPIO switch that controls the IRLZ44N MOSFET. You never interact with this directly — it's turned on/off automatically by the fan entity.

### Manual Mode
When on, the fan runs continuously at the `Set Speed` value regardless of temperature. Useful for testing or forcing the fan on from HA.

- Turning the **physical switch to Auto (I)** cancels manual mode automatically
- Manual mode **always starts as off on boot** (`ALWAYS_OFF`) so a reboot with the switch in Auto position won't leave the fan stuck on

### Child Mode
When on, the physical **Boost switch (II) does nothing**. The fan still works normally in Auto mode. Designed for households with young children who might flick the switch to boost.

- Turning child mode on while boost is active immediately drops back to auto behaviour
- Turning child mode off while boost is active immediately goes to full speed

---

## Temperature Sensor

```yaml
- platform: dallas_temp
  address: $dallas_addr
  update_interval: 2s
```

Reads every 2 seconds. The `on_value` lambda runs the core logic:

1. Skip if reading is `nan` (sensor disconnected or faulty)
2. Skip if boost is active and child mode is off (boost controls the fan)
3. Skip if manual mode is active (manual controls the fan)
4. Skip if switch is at O (fan should be off)
5. Otherwise — if temp ≥ set threshold, turn fan on at set speed. If below, turn fan off.

The 2 second interval means after any mode change, the fan will respond within 2 seconds without needing extra logic.

---

## RPM Sensor

```yaml
- platform: pulse_counter
  pin: D7
  update_interval: 5s
  filters:
    - multiply: 0.5
    - sliding_window_moving_average:
        window_size: 6
        send_every: 1
```

Reads tach pulses from **one fan only** on D7. Standard fans emit 2 pulses per revolution so `multiply: 0.5` converts pulse count to RPM. The sliding window average smooths out noise — with a 5s update interval and window of 6, this gives a 30 second rolling average.

> ⚠️ If D7 is left unconnected (floating) it will pick up PWM noise and show wildly incorrect readings (30,000+ RPM). Connect one fan's tach wire or set `internal: true` on this sensor to hide it from HA.

If your fan reads double the expected RPM, change `multiply: 0.5` to `multiply: 0.25`. If it reads half, change to `multiply: 1.0`.

---

## Physical Switch

Two binary sensors on D4 (Auto) and D5 (Boost) with `inverted: true` and `pullup: true`. The inversion is needed because pull-ups hold the pin HIGH when the switch is open, which would otherwise read as ON — inverting corrects this so open = OFF, closed = ON.

50ms debounce filters on both prevent false triggers from switch bounce.

| Switch Position | D4 (sw_auto) | D5 (sw_boost) |
|----------------|-------------|--------------|
| O (Off) | OFF | OFF |
| I (Auto) | ON | OFF |
| II (Boost) | OFF | ON |

### on_press / on_release logic

**Auto pressed:** Turns off manual mode, turns fan off (temp loop brings it back within 2s if needed)

**Auto released:** If boost is also off (switch moved to O), turns fan off

**Boost pressed:** If child mode off — full speed. If child mode on — blocked.

**Boost released:** If auto is also off (switch moved to O), turns fan off

---

## Fan Entity

```yaml
fan:
  - platform: speed
    internal: true
```

`internal: true` hides the fan entity from Home Assistant completely, preventing accidental control from the HA UI. The fan can only be controlled by the switch and temp logic. Speed and on/off state is still visible through the RPM sensor and other entities.

---

## PWM Output

```yaml
output:
  - platform: esp8266_pwm
    pin: D3
    min_power: 0.05
    frequency: 20.0kHz
```

`min_power: 0.05` sets the minimum duty cycle to 5% — this is the minimum speed for Noctua fans to spin reliably. If you're using different fans that stall at low PWM, increase this value. If your fans spin fine from 0%, set it to `0.0`.

`frequency: 20.0kHz` puts the PWM above the audible range (20kHz) to prevent the fan motor whine you'd hear at lower frequencies.
