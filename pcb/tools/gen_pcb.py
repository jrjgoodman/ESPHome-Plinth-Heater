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

W, H = 100.0, 35.0         # long strip to suit a plinth
# ref: (x, y, rotation_deg). All parts on the top side.
PLACE = {
    # MCU at the right end, antenna pointing off the right edge
    'U3': (89.5, 15.0, 270),
    'C8': (77.0, 18.0, 90), 'C9': (82.0, 4.0, 0), 'C10': (85.0, 4.0, 0),
    'R5': (88.0, 4.0, 0), 'C11': (91.0, 4.0, 0),
    'SW2': (82.0, 28.5, 0), 'SW1': (90.5, 28.5, 0),
    'D4': (20.0, 15.0, 0), 'R6': (20.0, 18.0, 0),
    # 12 V in + OR-ing diodes, top left
    'J1': (3.5, 6.0, 0),
    'D1': (15.0, 6.0, 90), 'C1': (18.5, 6.0, 90),
    'D2': (22.0, 6.0, 90), 'D3': (26.0, 6.0, 90),
    # 3.3 V buck
    'C2': (30.0, 3.5, 0), 'C3': (34.0, 3.5, 0), 'C4': (37.5, 3.5, 90),
    'U1': (33.0, 8.5, 0), 'C5': (33.0, 12.0, 0),
    'L1': (40.0, 9.0, 0),
    'R1': (36.5, 14.0, 0), 'R2': (36.5, 16.5, 0),
    'C6': (45.0, 6.0, 90), 'C7': (48.0, 6.0, 90),
    # Fan switch + PWM
    'Q3': (51.0, 13.0, 0), 'R9': (51.0, 17.0, 0), 'C12': (53.0, 3.5, 0),
    'Q2': (56.0, 13.0, 0), 'R8': (56.0, 17.0, 0), 'R7': (59.5, 15.0, 90),
    'Q1': (44.0, 15.0, 0), 'R10': (44.0, 19.0, 0), 'R11': (47.5, 19.0, 0),
    # USB-C on the top edge
    'J2': (68.0, 4.5, 180),
    'U2': (68.0, 13.0, 0), 'R3': (63.0, 13.0, 0), 'R4': (73.0, 13.0, 0),
    # Fan headers + sensor/switch connectors along the bottom edge
    'J3': (10.0, 26.0, 270), 'J4': (24.0, 26.0, 270), 'J5': (38.0, 26.0, 270),
    'R12': (9.0, 20.0, 0), 'R13': (23.0, 21.0, 0), 'R14': (33.0, 20.5, 0),
    'J6': (48.0, 26.0, 0), 'J7': (59.0, 26.0, 0), 'J8': (70.0, 26.0, 0),
    'R15': (44.5, 21.5, 0),
}

EDGE_BOTTOM = {'J3', 'J4', 'J5', 'J6', 'J7', 'J8'}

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
    if ref in EDGE_BOTTOM:  # push right-angle connectors so the mouth sits on the bottom edge
        bb = f.GetBoundingBox(False, False)
        f.Move(pcbnew.VECTOR2I(0, mm(H) - bb.GetBottom()))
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
