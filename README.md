# 🌡️ Kitchen Plinth Heater: ESPHome Controller

An ESPHome controller for a kitchen plinth heater. It pushes warm air through the plinth heat exchanger with three quiet PWM fans when the heat pump or UFH flow reaches a set temperature.

Works standalone. Home Assistant adds remote control and monitoring.

**v2** is a custom PCB with an ESP32-S3-MINI-1. **v1** (Wemos D1 Mini on perfboard) is kept in [`legacy/`](legacy/).

## ✨ Features

- 🌡️ **Feed and return sensors**: two DS18B20s. Pick which one drives the fans. Delta T reported
- 💨 **3 right-angle 4-pin fan headers**, PWM to the Intel 4-wire spec (25 kHz). All plugs go in from one edge
- 📊 **RPM for every fan** plus a **Fan Fault** alarm if any fan stalls
- 🔌 **One 12 V input**, on-board 3.3 V regulator, high side fan power switch
- 🔁 **USB-C** for flashing and logs
- Auto / Boost / Off physical switch, Child Mode, Manual Mode (same as v1)
- All logic runs on the ESP, so it survives HA outages. Settings restored after power cuts

## 📁 Repository structure

```
/
├── README.md
├── kitchen-plinth-heater.yaml   # ESPHome config, v2 PCB (ESP32-S3)
├── secrets.example.yaml         # copy to secrets.yaml
├── hardware.md                  # connectors, BOM, design notes, pre-order checks
├── pins.md                      # GPIO map
├── esphome-config.md            # YAML walkthrough
├── pcb/                         # KiCad 7 project, BOM, CPL, generator scripts
└── legacy/
    └── kitchen-plinth-heater-d1mini.yaml   # v1 config
```

## 🚀 Quick start (v2)

1. Order the PCB (see [`pcb/README.md`](pcb/README.md). Routing is not done yet)
2. Copy `secrets.example.yaml` to `secrets.yaml` and fill it in
3. Flash over USB-C, read the two sensor addresses from the log, put them in the YAML, reflash
4. Wire up per [hardware.md](hardware.md)

## 🔗 Credits

v1 hardware was based on [3ative's PWM Fan Controller](https://github.com/3ative/PWM-Fan-controller).

## References

- [Intel 4-Wire PWM Controlled Fans Specification rev 1.2](https://www.mikrocontroller.net/attachment/670442/4-Wire_PWM_Controlled_Fans.pdf)
- [ESP32-S3-MINI-1 datasheet](https://documentation.espressif.com/esp32-s3-mini-1_mini-1u_datasheet_en.pdf)
- [TPS62933 datasheet](https://www.ti.com/lit/ds/symlink/tps62933.pdf)
- [Arctic P8 PWM PST CO spec sheet](https://www.arctic.de/media/ea/16/36/1697784959/Spec_Sheet_P8_PWM_PST_CO_EN.pdf)
- [DS18B20 datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/ds18b20.pdf)
- [ESPHome dallas_temp](https://esphome.io/components/sensor/dallas_temp.html), [pulse_counter](https://esphome.io/components/sensor/pulse_counter.html), [OTA](https://esphome.io/components/ota/esphome/)
