#!/usr/bin/env python3
"""Build plinth-heater.kicad_pcb from the exported netlist, with placement.

Usage (KiCad 7 python):  python3 tools/gen_pcb.py plinth.net out.kicad_pcb
Routing is done afterwards (see README.md and tools/route.py).
"""
import sys, os, runpy, io, contextlib
import pcbnew
sys.path.insert(0, os.path.dirname(__file__))
from sexp import parse, find

netfile, out = sys.argv[1], sys.argv[2]
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(os.path.dirname(__file__), 'gen_schematic.py'))
P = g['P']
FP = '/usr/share/kicad/footprints/'
mm = pcbnew.FromMM

W, H = 56.0, 46.0          # board size (compact layout)
# ref: (x, y, rotation_deg). All parts on the top side.
PLACE = {
    # MCU, antenna at the top edge. Module body 15.4 x 20.5 mm
    'U3': (24.0, 10.5, 0),
    'C8': (13.5, 13.0, 90), 'C9': (14.8, 17.0, 90), 'C10': (33.0, 8.0, 90),
    'R5': (33.0, 12.0, 90), 'C11': (33.0, 15.0, 90),
    'SW2': (22.0, 25.0, 0), 'SW1': (30.5, 25.0, 0),
    'D4': (38.0, 23.0, 0), 'R6': (38.0, 25.5, 0),
    # 3.3 V buck, left of the module
    'L1': (4.0, 9.0, 0), 'C6': (10.5, 7.5, 0), 'C7': (10.5, 10.5, 0),
    'U1': (5.0, 15.0, 0), 'C5': (5.0, 12.3, 0),
    'R1': (9.0, 14.0, 90), 'R2': (9.0, 17.2, 90),
    'C2': (3.0, 19.5, 0), 'C3': (7.5, 19.5, 0), 'C4': (11.5, 17.0, 90),
    # Power OR-ing diodes
    'D2': (13.5, 23.0, 0), 'D3': (13.5, 26.8, 0), 'D1': (13.5, 30.6, 0), 'C1': (13.5, 33.6, 0),
    # USB-C on the left edge, 12 V terminal bottom left
    'J2': (4.5, 29.0, 270),
    'U2': (20.5, 31.0, 0), 'R3': (17.0, 34.5, 0), 'R4': (20.5, 34.5, 0),
    'J1': (4.0, 40.5, 0),
    # Fan switch + PWM, right of the module
    'Q3': (37.5, 8.5, 0), 'R9': (37.5, 12.0, 0), 'C12': (40.0, 15.0, 0),
    'Q2': (42.5, 8.5, 0), 'R7': (46.0, 10.5, 90), 'R8': (42.5, 12.0, 0),
    'Q1': (37.5, 18.5, 0), 'R10': (42.0, 17.5, 0), 'R11': (42.0, 19.5, 0),
    # Fan headers along the bottom edge
    'J3': (15.0, 41.5, 0), 'J4': (26.5, 41.5, 0), 'J5': (38.0, 41.5, 0),
    'R12': (18.0, 36.5, 0), 'R13': (29.5, 36.5, 0), 'R14': (41.0, 36.5, 0),
    # Sensor + switch connectors down the right edge
    'J6': (52.5, 3.0, 270), 'J7': (52.5, 15.0, 270), 'J8': (52.5, 27.0, 270),
    'R15': (46.0, 24.0, 90),
}

# nets from KiCad netlist
root = parse(open(netfile).read())[0]
padnet = {}
for n in find(find(root, 'nets')[0], 'net'):
    name = str(find(n, 'name')[0][1]).lstrip('/')
    for x in find(n, 'node'):
        padnet[(str(find(x, 'ref')[0][1]), str(find(x, 'pin')[0][1]))] = name

board = pcbnew.BOARD()
board.SetCopperLayerCount(2)
ds = board.GetDesignSettings()
# Conservative rules; check against JLCPCB's published capabilities before ordering
ds.m_TrackMinWidth = mm(0.2)
ds.m_ViasMinSize = mm(0.6)
ds.m_ViasMinDrill = mm(0.3)
ds.m_MinClearance = mm(0.2)
ds.m_CopperEdgeClearance = mm(0.3)
ds.m_HoleToHoleMin = mm(0.5)
ds.SetCustomTrackWidth(mm(0.25))

nets = {}
def net(name):
    if name not in nets:
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        nets[name] = ni
    return nets[name]

# Power nets get a wider class in the Specctra file (see route.py)
POWER = ['+12V_IN', '+12V', 'VBUCK', 'VBUS', 'SW', '+3V3', 'GND', 'FAN_12V']
for ref, p in P.items():
    if ref.startswith('#'):
        continue
    lib, name = p['fp'].split(':')
    f = pcbnew.FootprintLoad(FP + lib + '.pretty', name)
    f.SetReference(ref)
    f.SetValue(p['val'])
    f.SetFPIDAsString(p['fp'])
    for k in ('LCSC', 'MPN'):
        f.SetProperty(k, p[k.lower()])
    x, y, rot = PLACE[ref]
    f.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
    f.SetOrientationDegrees(rot)
    for pad in f.Pads():
        k = (ref, pad.GetNumber())
        if k in padnet:
            pad.SetNet(net(padnet[k]))
    board.Add(f)

# outline
def line(x1, y1, x2, y2):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1))); s.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); board.Add(s)
for a in [(0, 0, W, 0), (W, 0, W, H), (W, H, 0, H), (0, H, 0, 0)]:
    line(*a)

board.Save(out)
print('saved', out, 'footprints', len(board.GetFootprints()), 'nets', len(nets))
