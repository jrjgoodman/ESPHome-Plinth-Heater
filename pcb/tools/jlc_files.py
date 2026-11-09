#!/usr/bin/env python3
"""Write JLCPCB BOM and CPL (pick and place) CSVs from plinth-heater.kicad_pcb.

Usage: python3 tools/jlc_files.py plinth-heater.kicad_pcb out_dir
Rotations are KiCad rotations. JLCPCB sometimes needs a correction per part:
always check the placement preview on the JLCPCB order page.
"""
import sys, os, csv
import pcbnew

pcb, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
b = pcbnew.LoadBoard(pcb)
groups = {}
cpl = []
for f in b.GetFootprints():
    ref = f.GetReference()
    if ref.startswith('H'):
        continue
    lcsc = f.GetProperty('LCSC') if f.HasProperty('LCSC') else ''
    key = (f.GetValue(), f.GetFPIDAsString().split(':')[-1], lcsc)
    groups.setdefault(key, []).append(ref)
    pos = f.GetPosition()
    cpl.append([ref, f'{pcbnew.ToMM(pos.x):.3f}mm', f'{-pcbnew.ToMM(pos.y):.3f}mm',
                'Top' if f.GetLayer() == pcbnew.F_Cu else 'Bottom', f'{f.GetOrientationDegrees() % 360:.0f}'])

def natkey(r):
    import re
    m = re.match(r'([A-Z]+)(\d+)', r)
    return (m.group(1), int(m.group(2))) if m else (r, 0)

with open(os.path.join(outdir, 'BOM-JLCPCB.csv'), 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #', 'Qty'])
    for (val, fp, lcsc), refs in sorted(groups.items(), key=lambda kv: natkey(sorted(kv[1], key=natkey)[0])):
        refs = sorted(refs, key=natkey)
        w.writerow([val, ','.join(refs), fp, lcsc, len(refs)])
with open(os.path.join(outdir, 'CPL-JLCPCB.csv'), 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    for row in sorted(cpl, key=lambda r: natkey(r[0])):
        w.writerow(row)
print('BOM lines', len(groups), 'CPL parts', len(cpl))
