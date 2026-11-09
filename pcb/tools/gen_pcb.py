#!/usr/bin/env python3
"""Build plinth-heater.kicad_pcb from the exported netlist, with placement.

Usage (KiCad 7 python):  python3 tools/gen_pcb.py plinth.net out.kicad_pcb
Routing is done afterwards with Freerouting (see tools/route.sh).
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

W, H = 80.0, 56.0          # board size
# ref: (x, y, rotation_deg, side)   side 'F' only (single sided assembly)
PLACE = {
    # MCU, antenna at top edge (module 15.4 x 20.5, footprint origin 10.25 below module top edge... see notes)
    'U3': (40.0, 10.5, 0),
    'C8': (29.5, 13.0, 90), 'C9': (29.5, 17.0, 90), 'C10': (49.0, 13.0, 90),
    'R5': (49.5, 19.5, 90), 'C11': (49.5, 22.5, 90),
    'SW1': (58.0, 24.0, 0), 'SW2': (22.0, 24.0, 0),
    'R6': (52.5, 25.5, 0), 'D4': (52.5, 28.0, 0),
    # Power input + buck (left)
    'J1': (6.5, 46.0, 90),
    'D1': (14.0, 36.0, 90), 'C1': (17.5, 36.0, 90),
    'D2': (8.0, 28.0, 90), 'D3': (13.0, 28.0, 90),
    'C2': (6.0, 20.5, 0), 'C3': (6.0, 17.5, 0), 'C4': (9.5, 23.0, 90),
    'U1': (12.0, 17.5, 0), 'C5': (12.0, 13.5, 0),
    'L1': (13.0, 9.5, 0),
    'R1': (17.0, 14.5, 90), 'R2': (17.0, 18.0, 90),
    'C6': (7.5, 8.5, 0), 'C7': (7.5, 11.5, 0),
    # USB (bottom middle)
    'J2': (32.0, 51.8, 0),
    'U2': (32.0, 41.5, 0), 'R3': (26.5, 44.0, 90), 'R4': (37.5, 44.0, 90),
    # Fan switch + PWM (right middle)
    'Q3': (62.0, 34.0, 0), 'R9': (62.0, 30.0, 0), 'C12': (66.0, 30.0, 90),
    'Q2': (57.0, 34.0, 0), 'R7': (53.5, 35.5, 90), 'R8': (53.5, 32.0, 90),
    'Q1': (57.0, 41.0, 0), 'R10': (53.5, 42.5, 90), 'R11': (53.5, 39.0, 90),
    # Fan headers on the right edge
    'J3': (75.5, 11.0, 270), 'J4': (75.5, 24.5, 270), 'J5': (75.5, 38.0, 270),
    'R12': (68.0, 14.0, 90), 'R13': (68.0, 24.0, 90), 'R14': (68.0, 40.0, 90),
    # Sensor + switch connectors on the bottom edge
    'J6': (47.0, 51.5, 0), 'J7': (58.5, 51.5, 0), 'J8': (70.0, 51.5, 0),
    'R15': (46.0, 45.0, 0),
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

# M3 mounting holes (non plated)
for i, (x, y) in enumerate([(3.5, 3.5), (W - 3.5, 3.5), (21.0, 52.5)]):
    h = pcbnew.FootprintLoad(FP + 'MountingHole.pretty', 'MountingHole_3.2mm_M3')
    h.SetReference(f'H{i+1}'); h.SetValue('M3')
    h.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
    board.Add(h)

board.Save(out)
print('saved', out, 'footprints', len(board.GetFootprints()), 'nets', len(nets))
