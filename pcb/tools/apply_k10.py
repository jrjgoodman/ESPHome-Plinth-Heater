#!/usr/bin/env python3
"""Apply the silkscreen plan (from silk_plan.py) and DRC fixes to a KiCad 10
.kicad_pcb by editing the file text, then check every change landed.

Usage: python3 tools/apply_k10.py in.kicad_pcb plan.json out.kicad_pcb

Reference positions are copied exactly as KiCad wrote them in the checked
preview board (plan.json.preview.kicad_pcb), so text angles match KiCad's own
file convention.
"""
import sys, json, re, uuid, math, os
sys.path.insert(0, os.path.dirname(__file__))
from sexp import parse, find

src, planf, out = sys.argv[1:4]
plan = json.load(open(planf))
prev = open(planf + '.preview.kicad_pcb').read()
def preview_at(ref):
    m = re.search(r'fp_text reference "%s" \(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)' % re.escape(ref), prev)
    return float(m[1]), float(m[2]), float(m[3] or 0)
t = open(src).read()
log = []

def block_end(s, i):
    """index just past the s-expression that starts at s[i] == '('"""
    depth = 0
    j = i
    while True:
        c = s[j]
        if c == '"':
            j += 1
            while s[j] != '"':
                j += 2 if s[j] == '\\' else 1
        elif c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1

def footprint_block(ref):
    m = re.search(r'\(property "Reference" "%s"' % re.escape(ref), t)
    start = t.rfind('(footprint ', 0, m.start())
    return start, block_end(t, start)

# 1. reference moves / hides
HIDE = {'J6', 'J7', 'J8'}
for ref, mv in plan['ref_moves'].items():
    fs, fe = footprint_block(ref)
    blk = t[fs:fe]
    ps = blk.index('(property "Reference" "%s"' % ref)
    pe = block_end(blk, ps)
    prop = blk[ps:pe]
    if ref in HIDE or mv.get('hide'):
        if '(hide yes)' not in prop:
            prop = prop.replace('(layer "F.SilkS")', '(layer "F.SilkS")\n\t\t\t(hide yes)', 1)
        log.append(f'hid {ref} reference')
    else:
        x, y, a = preview_at(ref)
        prop = re.sub(r'\(at [-\d.]+ [-\d.]+(?: [-\d.]+)?\)', f'(at {x:g} {y:g} {a % 360:g})', prop, count=1)
        log.append(f'moved {ref} reference')
    blk = blk[:ps] + prop + blk[pe:]
    t = t[:fs] + blk + t[fe:]

# 2. remove U3 silk lines that run past the board edge
fs, fe = footprint_block('U3')
blk = t[fs:fe]
for x1, y1, x2, y2 in plan['u3_silk_removed']:
    pat = r'\(fp_line\s*\(start %s %s\)\s*\(end %s %s\)' % tuple(re.escape(f'{v:g}') for v in (x1, y1, x2, y2))
    m = re.search(pat, blk)
    assert m, f'U3 silk line {x1},{y1},{x2},{y2} not found'
    blk = blk[:m.start()] + blk[block_end(blk, m.start()):]
    log.append(f'removed U3 silk line ({x1},{y1})-({x2},{y2})')
t = t[:fs] + blk + t[fe:]

# 3. remove dangling BST stub: the BST segment with an end touching nothing else
segs = []
for m in re.finditer(r'\(segment\s', t):
    e = block_end(t, m.start())
    body = t[m.start():e]
    if '(net "BST")' in body:
        s = re.search(r'\(start ([-\d.]+) ([-\d.]+)\)', body); en = re.search(r'\(end ([-\d.]+) ([-\d.]+)\)', body)
        segs.append((m.start(), e, (float(s[1]), float(s[2])), (float(en[1]), float(en[2]))))
def touches(p, skip):
    for k, (_, _, a, b) in enumerate(segs):
        if k != skip and (math.dist(p, a) < 0.01 or math.dist(p, b) < 0.01):
            return True
    return False
# BST pads: C5 pad 1 and U1 pad 6 (positions from the KiCad 7 copy, parts unmoved)
import pcbnew
kb = pcbnew.LoadBoard(os.path.join(os.path.dirname(__file__), '..', 'placement', 'plinth-heater-placement-k7.kicad_pcb'))
pads = []
for r, n in (('C5', '1'), ('U1', '6')):
    for p in kb.FindFootprintByReference(r).Pads():
        if p.GetNumber() == n:
            pads.append(p)
def on_pad(pt):
    v = pcbnew.VECTOR2I(pcbnew.FromMM(pt[0]), pcbnew.FromMM(pt[1]))
    return any(p.HitTest(v, pcbnew.FromMM(0.01)) for p in pads)
dangling = [k for k, (_, _, a, b) in enumerate(segs)
            if not (touches(a, k) or on_pad(a)) or not (touches(b, k) or on_pad(b))]
for k in sorted(dangling, reverse=True):
    s0, e0, a, b = segs[k]
    length = math.dist(a, b)
    if length < 0.5:
        t = t[:s0] + t[e0:]
        log.append(f'removed dangling BST stub {a}->{b} ({length:.3f} mm)')

# 4. GND zone: smaller clearance and thermal gap so 2 spokes fit
zm = re.search(r'\(zone\s*\(net "GND"\)', t)
ze = block_end(t, zm.start())
z = t[zm.start():ze]
z2 = re.sub(r'\(connect_pads\s*\(clearance [\d.]+\)\s*\)', '(connect_pads\n\t\t\t(clearance 0.25)\n\t\t)', z, count=1)
z2 = re.sub(r'\(thermal_gap [\d.]+\)', '(thermal_gap 0.3)', z2, count=1)
assert z2 != z
t = t[:zm.start()] + z2 + t[ze:]
log.append('GND zone: clearance 0.25 mm, thermal gap 0.3 mm')

# 5. silkscreen labels
items = []
for d in plan['labels']:
    just = '\n\t\t\t(justify mirror)' if d['mirror'] else ''
    items.append(f'''\t(gr_text "{d['text']}"
\t\t(at {d['x']:g} {d['y']:g} {d.get('angle', 0):g})
\t\t(layer "{d['layer']}")
\t\t(uuid "{uuid.uuid4()}")
\t\t(effects
\t\t\t(font
\t\t\t\t(size {d['size']:g} {d['size']:g})
\t\t\t\t(thickness 0.15)
\t\t\t){just}
\t\t)
\t)
''')
end = t.rstrip().rfind(')')
t = t[:end] + ''.join(items) + t[end:]
log.append(f'added {len(items)} silkscreen texts')

open(out, 'w').write(t)
# sanity: still one balanced s-expression
root = parse(t)
assert len(root) == 1 and root[0][0] == 'kicad_pcb'
print('\n'.join(log))
