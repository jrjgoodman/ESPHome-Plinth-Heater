#!/usr/bin/env python3
"""Plan silkscreen labels and reference moves on the KiCad 7 board, check them
with KiCad's DRC, and print the result as JSON for apply_k10.py.

Usage: python3 tools/silk_plan.py plinth-heater.kicad_pcb plan.json
"""
import sys, json
import pcbnew

src, out = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(src)
mm, tomm = pcbnew.FromMM, pcbnew.ToMM
EDGE = b.GetBoardEdgesBoundingBox()
W, H = tomm(EDGE.GetWidth()) - 0.1, tomm(EDGE.GetHeight()) - 0.1

# --- new board texts: (text, x, y, size, layer, mirror)
LABELS = []
def add(text, x, y, size=0.8, layer='F.SilkS', mirror=False, fixed=False, angle=0):
    LABELS.append(dict(text=text, x=x, y=y, size=size, layer=layer, mirror=mirror, fixed=fixed, angle=angle))

# Fan headers: pin 1 (GND) at the footprint origin, pins 2..4 at -2.54 mm steps in x.
# Pin legend sits right above the pads; the name is placed by search (anchor=True).
for ref, name in (('J3', 'FAN1'), ('J4', 'FAN2'), ('J5', 'FAN3')):
    p = b.FindFootprintByReference(ref).GetPosition()
    x0, y0 = tomm(p.x), tomm(p.y)
    add(name, x0 + 2.8, y0 - 1.6, angle=90)   # vertical, just right of pin 1
    for i, lab in enumerate(('G', '+', 'T', 'P')):        # GND, +12V, Tach, PWM
        add(lab, x0 - 2.54 * i, y0 - 2.15, fixed=True)
# JST XH: pins at +2.5 mm steps
for ref, name, pins in (('J6', 'FEED', ('G', 'D', '+')), ('J7', 'RETURN', ('G', 'D', '+')),
                        ('J8', 'SWITCH', ('G', 'I', 'II'))):
    p = b.FindFootprintByReference(ref).GetPosition()
    x0, y0 = tomm(p.x), tomm(p.y)
    add(name, x0 + 2.5, y0 - 4.4)
    for i, lab in enumerate(pins):
        add(lab, x0 + 2.5 * i, y0 - 3.0, fixed=True)
# 12 V input
p = b.FindFootprintByReference('J1').GetPosition()
x0, y0 = tomm(p.x), tomm(p.y)
add('+12V', x0, y0 + 6.6)
add('GND', x0 + 5.08, y0 + 6.6)
# Buttons
for ref, name in (('SW2', 'BOOT'), ('SW1', 'RESET')):
    p = b.FindFootprintByReference(ref).GetPosition()
    add(name, tomm(p.x), tomm(p.y) + 3.9)
# Back side
add('KITCHEN PLINTH HEATER v2.0', 47.0, 15.0, 1.5, 'B.SilkS', True, fixed=True)
add('ESP32-S3 / 3x PWM FAN / 2x DS18B20', 47.0, 17.6, 1.0, 'B.SilkS', True, fixed=True)

def mk_text(d):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(d['text'])
    t.SetLayer(b.GetLayerID(d['layer']))
    t.SetTextSize(pcbnew.VECTOR2I(mm(d['size']), mm(d['size'])))
    t.SetTextThickness(mm(0.15))
    t.SetPosition(pcbnew.VECTOR2I(mm(d['x']), mm(d['y'])))
    t.SetMirrored(d['mirror'])
    t.SetTextAngle(pcbnew.EDA_ANGLE(d['angle'], pcbnew.DEGREES_T))
    b.Add(t)
    return t
TEXTS = [(d, mk_text(d)) for d in LABELS]

# --- remove U3 silk that runs past the board edge
u3 = b.FindFootprintByReference('U3')
removed = []
for g in list(u3.GraphicalItems()):
    if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() == 'MGRAPHIC':
        bb = g.GetBoundingBox()
        if tomm(bb.GetRight()) > W:
            g = g.Cast(); s, e = g.GetStart0(), g.GetEnd0()
            removed.append([tomm(s.x), tomm(s.y), tomm(e.x), tomm(e.y)])
            u3.Remove(g)

# --- reference moves: search for a free spot for refs DRC flagged
def uid(x):
    return x.m_Uuid.AsString()

def silk_boxes(skip):
    sk = uid(skip)
    boxes = []
    for f in b.GetFootprints():
        for g in f.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS and uid(g) != sk:
                boxes.append(g.GetBoundingBox())
        r = f.Reference()
        if r.IsVisible() and r.GetLayer() == pcbnew.F_SilkS and uid(r) != sk:
            boxes.append(r.GetBoundingBox())
    for d in b.GetDrawings():
        if d.GetLayer() == pcbnew.F_SilkS and uid(d) != sk:
            boxes.append(d.GetBoundingBox())
    return boxes

def pad_boxes():
    out = []
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(pcbnew.F_Cu) or p.IsOnLayer(pcbnew.F_Mask):
                bb = p.GetBoundingBox(); bb.Inflate(mm(0.15)); out.append(bb)
    return out

def free(t):
    bb = t.GetBoundingBox()
    if tomm(bb.GetX()) < 0.4 or tomm(bb.GetY()) < 0.4 or tomm(bb.GetRight()) > W - 0.4 or tomm(bb.GetBottom()) > H - 0.4:
        return False
    if tomm(bb.GetRight()) > 94.5:          # keep clear of the antenna end
        return False
    for o in PADS:
        if bb.Intersects(o): return False
    for o in silk_boxes(t):
        if bb.Intersects(o): return False
    return True

PADS = pad_boxes()
moves = {}
bad_fixed = []
for d, t in TEXTS:
    if d['layer'] != 'F.SilkS':
        continue
    if d['fixed']:
        if not free(t): bad_fixed.append(d['text'] + '@' + str(d['x']))
        continue
    for r in [x * 0.25 for x in range(0, 25)]:
        done = False
        for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, -r), (0, r), (r, -r), (-r, -r), (r, r), (-r, r)):
            t.SetPosition(pcbnew.VECTOR2I(mm(d['x'] + dx), mm(d['y'] + dy)))
            if free(t):
                d['x'] = round(d['x'] + dx, 3); d['y'] = round(d['y'] + dy, 3); done = True; break
        if done: break
    else:
        bad_fixed.append('NOFIT ' + d['text'])
for ref in ('J1', 'U2', 'C7', 'C1', 'D2', 'D3', 'J6', 'J7', 'J8', 'J3', 'J4', 'J5'):
    f = b.FindFootprintByReference(ref)
    t = f.Reference()
    c = f.GetPosition()
    best = None
    for r in [x * 0.5 for x in range(1, 17)]:
        for ang in (0, 90):
            for dx, dy in ((0, -r), (0, r), (-r, 0), (r, 0), (-r, -r), (r, -r), (-r, r), (r, r)):
                t.SetTextAngle(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
                t.SetPosition(pcbnew.VECTOR2I(c.x + mm(dx), c.y + mm(dy)))
                if free(t):
                    best = (dx, dy, ang); break
            if best: break
        if best: break
    if not best:
        t.SetVisible(False)
        moves[ref] = dict(hide=True)
        continue
    p0 = t.GetPos0()
    moves[ref] = dict(x=round(tomm(p0.x), 4), y=round(tomm(p0.y), 4), angle=best[2])

ok = pcbnew.WriteDRCReport(b, out + '.drc.rpt', pcbnew.EDA_UNITS_MILLIMETRES, False)
json.dump(dict(labels=LABELS, ref_moves=moves, u3_silk_removed=removed), open(out, 'w'), indent=1)
b.Save(out + '.preview.kicad_pcb')
print('labels', len(LABELS), 'moves', moves, 'removed U3 silk', removed, 'problems', bad_fixed)
