#!/usr/bin/env python3
"""Placement checks: courtyard overlaps, parts off the board, copper in the antenna keepout."""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
edge = b.GetBoardEdgesBoundingBox()
U3 = b.FindFootprintByReference('U3')
keep = [z for z in U3.Zones()][0]
boxes = []
for f in b.GetFootprints():
    f.BuildCourtyardCaches()
    c = f.GetCourtyard(pcbnew.F_CrtYd)
    if f.GetReference() == 'U3' or not c.OutlineCount():
        # pads + fab outline only (ignore the antenna keepout)
        bb = pcbnew.BOX2I()
        for p in f.Pads():
            bb.Merge(p.GetBoundingBox())
        for d in f.GraphicalItems():
            if d.GetLayer() == pcbnew.F_Fab:
                bb.Merge(d.GetBoundingBox())
    else:
        bb = c.BBox()
    boxes.append((f.GetReference(), bb, f))
bad = 0
for i in range(len(boxes)):
    r, bb, f = boxes[i]
    if not edge.Contains(bb.GetOrigin()) or not edge.Contains(bb.GetEnd()):
        # allow USB-C shell/terminal to touch the edge
        print('outside board edge:', r, round(pcbnew.ToMM(bb.GetX()),2), round(pcbnew.ToMM(bb.GetY()),2), round(pcbnew.ToMM(bb.GetRight()),2), round(pcbnew.ToMM(bb.GetBottom()),2)); bad += 1
    for j in range(i + 1, len(boxes)):
        if bb.Intersects(boxes[j][1]):
            print('overlap:', r, boxes[j][0]); bad += 1
    if r != 'U3':
        for p in f.Pads():
            if keep.GetBoundingBox().Intersects(p.GetBoundingBox()) and keep.Outline().Collide(pcbnew.VECTOR2I(p.GetPosition()), 0) :
                print('pad in antenna keepout:', r, p.GetNumber()); bad += 1
print('problems:', bad)
