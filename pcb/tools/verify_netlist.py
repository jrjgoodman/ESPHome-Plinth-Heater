#!/usr/bin/env python3
"""Compare the KiCad-exported netlist with the netlist table in gen_schematic.py."""
import sys, os, runpy, io, contextlib
sys.path.insert(0, os.path.dirname(__file__))
from sexp import parse, find
netfile = sys.argv[1]
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(os.path.dirname(__file__), 'gen_schematic.py'))
want = {}
for net, conns in g['N'].items():
    for ref, pin in conns:
        if ref.startswith('#'): continue
        for num, _ in g['resolve'](ref, pin):
            want.setdefault(net, set()).add((ref, num))
got = {}
root = parse(open(netfile).read())[0]
for n in find(find(root, 'nets')[0], 'net'):
    name = str(find(n, 'name')[0][1]).lstrip('/')
    nodes = {(str(find(x, 'ref')[0][1]), str(find(x, 'pin')[0][1])) for x in find(n, 'node')}
    nodes = {x for x in nodes if not x[0].startswith('#')}
    if name.startswith('unconnected-') or name.startswith('Net-('):
        if len(nodes) > 1: print('UNEXPECTED NET', name, nodes); got['?'+name] = nodes
        continue
    got[name] = nodes
bad = 0
for net in sorted(set(want) | set(got)):
    if want.get(net) != got.get(net):
        bad += 1
        print('MISMATCH', net, 'missing:', sorted(want.get(net, set()) - got.get(net, set())), 'extra:', sorted(got.get(net, set()) - want.get(net, set())))
print('nets checked:', len(want), 'mismatches:', bad)
sys.exit(1 if bad else 0)
