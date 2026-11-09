# PCB (KiCad 7)

| File | What it is |
|------|------------|
| `plinth-heater.kicad_pro` | KiCad project |
| `plinth-heater.kicad_sch` | Schematic (generated) |
| `plinth-heater-schematic.pdf` | Schematic PDF |
| `plinth-heater.kicad_pcb` | Board: 100 x 30 mm, 2 layers, parts placed, **not routed** |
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
- [ ] **Routing**
- [ ] DRC
- [ ] Gerbers

### Routing

Option 1, by hand in KiCad: open `plinth-heater.kicad_pcb`, route, then add a GND pour on both layers.

Option 2, Freerouting: `tools/route.py` exports a Specctra file with a wider class (0.6 mm) for power nets, runs Freerouting headless, imports the result and pours GND on both layers:

```
python3 tools/route.py plinth-heater.kicad_pcb /path/to/freerouting-1.9.0.jar
```

Check the result in KiCad and run DRC before you order. Keep the area under the antenna (the keepout at the top edge) free of copper.

### Gerbers

In KiCad: File > Fabrication Outputs > Gerbers and Drill Files. Then upload with `jlcpcb/BOM-JLCPCB.csv` and `jlcpcb/CPL-JLCPCB.csv`. Regenerate the CPL after any part moves.

## Check before ordering

See the list at the end of [`../hardware.md`](../hardware.md).
