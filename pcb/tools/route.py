#!/usr/bin/env python3
"""Autoroute plinth-heater.kicad_pcb with Freerouting, then pour GND on both layers.

Usage:
  python3 tools/route.py plinth-heater.kicad_pcb /path/to/freerouting-1.9.0.jar   # full run
  python3 tools/route.py plinth-heater.kicad_pcb --dsn-only                        # just write the .dsn
  python3 tools/route.py plinth-heater.kicad_pcb --import-ses                      # import .ses, pour GND
"""
import sys, os, re, subprocess
import pcbnew

pcb, jar = sys.argv[1], sys.argv[2]
work = os.path.splitext(pcb)[0]
dsn, ses = work + '.dsn', work + '.ses'
POWER = ['+12V_IN', '+12V', 'VBUCK', 'VBUS', 'SW', '+3V3', 'FAN_12V', 'GND']
mm = pcbnew.FromMM

board = pcbnew.LoadBoard(pcb)
# drop any old tracks and zones so the run is repeatable
for t in list(board.GetTracks()):
    board.Remove(t)
for z in list(board.Zones()):
    board.Remove(z)
if jar != '--import-ses':
    assert pcbnew.ExportSpecctraDSN(board, dsn), 'DSN export failed'

# Add a wider class for power nets. Values in a KiCad Specctra file are in the
# file's (unit ...), which KiCad writes as um. Width only: clearance stays the
# board default so pad-to-pad rules are unchanged.
text = open(dsn).read()
unit = re.search(r'\(unit (\w+)\)', text).group(1)
per_mm = {'um': 1000, 'mm': 1, 'mil': 1000 / 25.4}[unit]
POWER_WIDTH_MM = 0.3   # fits the 0.3 mm TPS62933 pads and 0.4 mm ESP32 module pads
def q(n):
    return f'"{n}"' if re.search(r'[\s()"]', n) else n
# remove power nets from the default class
for n in POWER:
    text = re.sub(r'(\(class kicad_default[^)]*?)\s' + re.escape(q(n)) + r'(?=[\s)])', r'\1', text, count=1)
power_cls = '(class Power ' + ' '.join(q(n) for n in POWER) + \
    f' (circuit (use_via Via[0-1]_600:300_um)) (rule (width {POWER_WIDTH_MM * per_mm:g})))'
text = text.replace('(class kicad_default', power_cls + '\n    (class kicad_default', 1)
open(dsn, 'w').write(text)

mode = jar
if mode == '--import-ses':
    board = pcbnew.LoadBoard(pcb)
if mode == '--dsn-only':
    print('wrote', dsn); sys.exit(0)
if mode not in ('--import-ses',):
  subprocess.run(['java', '-Djava.awt.headless=true', '-jar', jar, '-de', dsn, '-do', ses, '-mp', '40', '-dct', '0'],
               check=True, timeout=1800)
assert pcbnew.ImportSpecctraSES(board, ses), 'SES import failed'

# GND pour on both layers
gnd = board.FindNet('GND')
W, H = 80.0, 56.0
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNetCode(gnd.GetNetCode())
    z.SetLocalClearance(mm(0.3))
    z.SetMinThickness(mm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    ol = z.Outline()
    ol.NewOutline()
    for x, y in [(0.3, 0.3), (W - 0.3, 0.3), (W - 0.3, H - 0.3), (0.3, H - 0.3)]:
        ol.Append(mm(x), mm(y))
    board.Add(z)
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
board.Save(pcb)
print('routed and saved', pcb)
