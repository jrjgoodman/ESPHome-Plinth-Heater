# ⚙️ ESPHome Configuration (v2)

The full YAML is in `kitchen-plinth-heater.yaml`. It is for the v2 PCB (ESP32-S3). The v1 D1 Mini config is in `legacy/`.

## Secrets

All keys and passwords come from `secrets.yaml`. Copy [`secrets.example.yaml`](secrets.example.yaml) to `secrets.yaml` and fill it in. `secrets.yaml` is in `.gitignore`.

| Secret | Used for |
|--------|----------|
| `wifi_ssid`, `wifi_password` | WiFi |
| `plinth_api_key` | API encryption, and OTA encryption |
| `plinth_ap_password` | Fallback AP |
| `plinth_ota_password` | Legacy D1 Mini config only |

OTA uses `encryption:` instead of a password. ESPHome docs say a password does not keep the firmware image confidential and recommend encryption. The v2 board is flashed over USB first, so no migration step is needed.

## First flash

1. Connect USB-C. Only the ESP32 is powered (fans stay off)
2. If the board does not show up, hold **BOOT**, press **RESET**, release **BOOT**
3. Flash from the ESPHome dashboard or `esphome run kitchen-plinth-heater.yaml`
4. Read the two DS18B20 addresses from the log and put them in `feed_addr` and `return_addr`. To tell them apart, warm one probe in your hand and see which reading rises
5. Reflash. Updates after this go over WiFi

Logs use `hardware_uart: USB_SERIAL_JTAG`, so they come out on the USB-C port.

## Feed and return sensors

| Entity | What it does |
|--------|--------------|
| Feed Temperature | DS18B20 on J6 |
| Return Temperature | DS18B20 on J7 |
| Delta T | Feed minus return, every 10 s |
| Control Sensor (select) | **Feed** or **Return**: which sensor the auto loop uses. Restored on reboot |

The control loop is a `script` (`control_loop`). It runs each time the selected sensor reports, and when you change the Control Sensor. Logic is the same as v1:

1. Skip if the reading is `nan`
2. Skip if boost is active and child mode is off
3. Skip if manual mode is on
4. Skip if the switch is at O
5. If temp ≥ Set Temp, run at Set Speed. Otherwise off

## Fans

| Item | Setting | Why |
|------|---------|-----|
| PWM output | `ledc`, 25000 Hz | Intel 4-wire spec rev 1.2: 25 kHz target, 21 to 28 kHz allowed |
| `inverted: true` | | Q1 (open drain) inverts the signal |
| `min_power: 0.06` | 6% | Arctic P8 PWM PST spec sheet: 0 rpm below 5% PWM |
| `zero_means_zero: true` | | 0% stays 0%, not `min_power` |
| Fan 1/2/3 RPM | `pulse_counter`, `multiply: 0.5` | Spec: 2 pulses per revolution |
| Fan Fault | `problem` binary sensor | On if the fan is on (≥ 10%) and any fan reads below 100 RPM for 30 s. P8 minimum speed is 200 RPM |

`Fan power` (IO4) switches +12 V to all three headers through Q3. It is `ALWAYS_OFF` at boot.

## Unchanged from v1

Set Temp, Set Speed, Manual Mode, Child Mode, the switch logic, the boot sequence and the internal fan entity all work as before. See the v1 notes in git history for the full walkthrough.

## Validation

`esphome config kitchen-plinth-heater.yaml` passes on ESPHome 2026.10.0. A full compile was not run here (the ESP-IDF toolchain download was blocked in the build environment), so do the first compile on your ESPHome install.
