# PCB (KiCad 7)

| File | What it is |
|------|------------|
| `plinth-heater.kicad_pro` | KiCad project |
| `plinth-heater.kicad_sch` | Schematic (generated) |
| `plinth-heater-schematic.pdf` | Schematic PDF |
| `plinth-heater.kicad_pcb` | **Routed board, KiCad 10 format**: 100 x 35 mm, 2 layers, GND pour both sides, silkscreen labels |
| `placement/plinth-heater-placement-k7.kicad_pcb` | Unrouted placement in KiCad 7 format, used by the scripts in `tools/` |
| `plinth.net` | Netlist exported from the schematic |
| `jlcpcb/BOM-JLCPCB.csv` | BOM with LCSC part numbers |
| `jlcpcb/CPL-JLCPCB.csv` | Pick and place positions |
| `tools/` | Scripts that generate all of the above |

## How the files are made

The netlist is a table in `tools/gen_schematic.py`. The schematic connects every pin with a net label, so the table is the single source of truth.

```
cd pcb
python3 tools/gen_schematic.py
kicad-cli sch export netlist -o plinth.net plinth-heater.kicad_sch
python3 tools/verify_netlist.py plinth.net     # schematic must match the table: 30 nets, 0 mismatches
python3 tools/gen_pcb.py plinth.net plinth-heater.kicad_pcb
python3 tools/check_place.py plinth-heater.kicad_pcb  # overlaps, edge, antenna keepout: must print "problems: 0"
python3 tools/jlc_files.py plinth-heater.kicad_pcb jlcpcb
```

Use the Python that comes with KiCad 7 (it has the `pcbnew` module). `gen_pcb.py` overwrites the board, so do not run it after you start routing by hand.

## Status

- [x] Schematic, netlist checked against the design table
- [x] Parts chosen with LCSC numbers
- [x] Placement
- [x] Routing (Freerouting 2.5.0: 0 unrouted, 0 violations)
- [x] Silkscreen labels: FAN1-3 with P/T/+/G pin legend, TEMP1/TEMP2/SWITCH with pin legend, +12V/GND, BOOT/RESET, board name on the back (`tools/silk_plan.py`, `tools/apply_k10.py`)
- [x] Final DRC in KiCad 10: 0 violations, 0 unconnected
- [ ] Gerbers

### Routing

`plinth-heater.dsn` is ready for the Freerouting autorouter. It has a 0.3 mm "Power" class for +12V_IN, +12V, VBUCK, VBUS, SW, +3V3, FAN_12V and GND (0.3 mm fits the regulator and ESP32 pads). Everything else uses the board default, 0.2 mm.

1. Install Java, and download `freerouting-1.9.0.jar` from the [Freerouting releases page](https://github.com/freerouting/freerouting/releases)
2. Route:
   ```
   java -jar freerouting-1.9.0.jar -de plinth-heater.dsn -do plinth-heater.ses -mp 40
   ```
   (or open the jar, load `plinth-heater.dsn`, press Autorouter, then File > Export Specctra Session File)
3. Bring the result back and pour GND on both layers:
   ```
   python3 tools/route.py plinth-heater.kicad_pcb --import-ses
   ```
   (or in KiCad: File > Import > Specctra Session, then add GND zones yourself)
4. Open in KiCad, run DRC, fix anything it flags

Keep copper out of the antenna area at the right-hand edge (the footprint has a keepout).

To regenerate the `.dsn` after moving parts: `python3 tools/route.py plinth-heater.kicad_pcb --dsn-only`

### Gerbers

In KiCad: File > Fabrication Outputs > Gerbers and Drill Files. Then upload with `jlcpcb/BOM-JLCPCB.csv` and `jlcpcb/CPL-JLCPCB.csv`. Regenerate the CPL after any part moves.

## Check before ordering

See the list at the end of [`../hardware.md`](../hardware.md).
