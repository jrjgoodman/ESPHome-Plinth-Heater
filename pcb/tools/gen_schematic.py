#!/usr/bin/env python3
"""Generate plinth-heater.kicad_sch (KiCad 7) from a netlist table.

Every pin gets a net label at its connection point, so the netlist below is
the single source of truth. Run with KiCad's python, then check with:
  kicad-cli sch erc ../plinth-heater.kicad_sch
"""
import os, uuid, sys
sys.path.insert(0, os.path.dirname(__file__))
from sexp import parse, dump, find, Str

LIB = '/usr/share/kicad/symbols/'
OUT = os.path.join(os.path.dirname(__file__), '..', 'plinth-heater.kicad_sch')
U = lambda: str(uuid.uuid4())

# ---------------------------------------------------------------------------
# Parts: ref -> (lib, symbol, value, footprint, LCSC, MPN, x, y)
# ---------------------------------------------------------------------------
R0402 = 'Resistor_SMD:R_0402_1005Metric'
C0402 = 'Capacitor_SMD:C_0402_1005Metric'
C0805 = 'Capacitor_SMD:C_0805_2012Metric'
SOT23 = 'Package_TO_SOT_SMD:SOT-23'
P = {}
def part(ref, lib, sym, val, fp, lcsc, mpn, x, y):
    g = 2.54
    P[ref] = dict(lib=lib, sym=sym, val=val, fp=fp, lcsc=lcsc, mpn=mpn, x=round(round(x / g) * g, 2), y=round(round(y / g) * g, 2))

# Power input and OR-ing
part('J1', 'Connector_Generic', 'Conn_01x02', '12V IN', 'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal', 'C474881', 'KF301-5.0-2P', 30, 40)
part('D1', 'Diode', 'SS34', 'SS34', 'Diode_SMD:D_SMA', 'C8678', 'SS34', 60, 40)
part('D2', 'Diode', 'SS34', 'SS34', 'Diode_SMD:D_SMA', 'C8678', 'SS34', 90, 40)
part('D3', 'Diode', 'SS34', 'SS34', 'Diode_SMD:D_SMA', 'C8678', 'SS34', 90, 60)
part('C1', 'Device', 'C', '10uF 25V', C0805, 'C15850', 'CL21A106KAYNNNE', 60, 60)
# Buck 3.3 V (TPS62933P datasheet table 10-2: 500 kHz, L 4.7uH, Rtop 31.3k, Rbot 10k, Cout 40uF typ)
part('U1', 'Regulator_Switching', 'TPS62933P', 'TPS62933P', 'Package_TO_SOT_SMD:SOT-583-8', 'C5219254', 'TPS62933PDRLR', 140, 50)
part('C2', 'Device', 'C', '10uF 25V', C0805, 'C15850', 'CL21A106KAYNNNE', 110, 70)
part('C3', 'Device', 'C', '10uF 25V', C0805, 'C15850', 'CL21A106KAYNNNE', 118, 70)
part('C4', 'Device', 'C', '100nF', C0402, 'C1525', 'CL05B104KO5NNNC', 126, 70)
part('C5', 'Device', 'C', '100nF', C0402, 'C1525', 'CL05B104KO5NNNC', 175, 35)
part('L1', 'Device', 'L', '4.7uH', 'Inductor_SMD:L_Sunlord_SWPA4030S', 'C57269', 'SWPA4030S4R7MT', 185, 50)
part('R1', 'Device', 'R', '31.6k', R0402, 'C11463', '0402WGF3162TCE', 175, 70)
part('R2', 'Device', 'R', '10k', R0402, 'C25744', '0402WGF1002TCE', 175, 85)
part('C6', 'Device', 'C', '22uF 25V', C0805, 'C45783', 'CL21A226MAQNNNE', 200, 70)
part('C7', 'Device', 'C', '22uF 25V', C0805, 'C45783', 'CL21A226MAQNNNE', 208, 70)
# USB-C (power for flashing + data)
part('J2', 'Connector', 'USB_C_Receptacle_USB2.0_16P', 'USB-C', 'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', 'C165948', 'TYPE-C-31-M-12', 40, 130)
part('R3', 'Device', 'R', '5.1k', R0402, 'C25905', '0402WGF5101TCE', 75, 150)
part('R4', 'Device', 'R', '5.1k', R0402, 'C25905', '0402WGF5101TCE', 83, 150)
part('U2', 'Power_Protection', 'USBLC6-2SC6', 'USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6', 'C7519', 'USBLC6-2SC6', 100, 120)
# MCU
part('U3', 'MCU_Espressif', 'ESP32-S3-MINI-1', 'ESP32-S3-MINI-1-N8', 'RF_Module:ESP32-S2-MINI-1', 'C2913206', 'ESP32-S3-MINI-1-N8', 190, 160)
part('C8', 'Device', 'C', '22uF 25V', C0805, 'C45783', 'CL21A226MAQNNNE', 140, 110)
part('C9', 'Device', 'C', '100nF', C0402, 'C1525', 'CL05B104KO5NNNC', 148, 110)
part('C10', 'Device', 'C', '100nF', C0402, 'C1525', 'CL05B104KO5NNNC', 156, 110)
part('R5', 'Device', 'R', '10k', R0402, 'C25744', '0402WGF1002TCE', 130, 135)
part('C11', 'Device', 'C', '1uF', C0402, 'C52923', 'CL05A105KA5NQNC', 130, 150)
part('SW1', 'Switch', 'SW_Push', 'RESET', 'Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A', 'C318884', 'TS-1187A-B-A-B', 120, 165)
part('SW2', 'Switch', 'SW_Push', 'BOOT', 'Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A', 'C318884', 'TS-1187A-B-A-B', 120, 180)
part('D4', 'Device', 'LED', 'RED', 'LED_SMD:LED_0603_1608Metric', 'C2286', 'KT-0603R', 140, 200)
part('R6', 'Device', 'R', '1k', R0402, 'C11702', '0402WGF1001TCE', 125, 200)
# Fan power switch: Q2 (N) drives Q3 (P, high side +12 V)
part('Q2', 'Transistor_FET', 'AO3400A', 'AO3400A', SOT23, 'C20917', 'AO3400A', 290, 60)
part('R7', 'Device', 'R', '100', R0402, 'C25076', '0402WGF1000TCE', 270, 65)
part('R8', 'Device', 'R', '100k', R0402, 'C25741', '0402WGF1003TCE', 280, 80)
part('Q3', 'Device', 'Q_PMOS_GSD', 'AO3407A', SOT23, 'C2890112', 'AO3407A', 320, 35)
part('R9', 'Device', 'R', '10k', R0402, 'C25744', '0402WGF1002TCE', 305, 25)
part('C12', 'Device', 'C', '10uF 25V', C0805, 'C15850', 'CL21A106KAYNNNE', 345, 50)
# Fan PWM: Q1 open drain to fan pin 4 (inverts)
part('Q1', 'Transistor_FET', 'AO3400A', 'AO3400A', SOT23, 'C20917', 'AO3400A', 290, 110)
part('R10', 'Device', 'R', '100', R0402, 'C25076', '0402WGF1000TCE', 270, 115)
part('R11', 'Device', 'R', '100k', R0402, 'C25741', '0402WGF1003TCE', 280, 130)
# Fan headers (Intel 4-wire: 1 GND, 2 +12V, 3 Sense, 4 Control)
# Right-angle pin headers so fan plugs go in from the board edge (no right-angle
# keyed fan header exists from Molex). Pin 1 is marked on the silkscreen.
FAN_FP = 'Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Horizontal'
part('J3', 'Connector_Generic', 'Conn_01x04', 'FAN1', FAN_FP, 'C492412', 'PZ254R-11-04P', 360, 100)
part('J4', 'Connector_Generic', 'Conn_01x04', 'FAN2', FAN_FP, 'C492412', 'PZ254R-11-04P', 360, 125)
part('J5', 'Connector_Generic', 'Conn_01x04', 'FAN3', FAN_FP, 'C492412', 'PZ254R-11-04P', 360, 150)
part('R12', 'Device', 'R', '10k', R0402, 'C25744', '0402WGF1002TCE', 320, 100)
part('R13', 'Device', 'R', '10k', R0402, 'C25744', '0402WGF1002TCE', 320, 125)
part('R14', 'Device', 'R', '10k', R0402, 'C25744', '0402WGF1002TCE', 320, 150)
# DS18B20 feed / return, switch
XH3 = 'Connector_JST:JST_XH_S3B-XH-A_1x03_P2.50mm_Horizontal'  # side entry
part('J6', 'Connector_Generic', 'Conn_01x03', 'TEMP FEED', XH3, 'C157928', 'S3B-XH-A(LF)(SN)', 360, 185)
part('J7', 'Connector_Generic', 'Conn_01x03', 'TEMP RETURN', XH3, 'C157928', 'S3B-XH-A(LF)(SN)', 360, 205)
part('R15', 'Device', 'R', '4.7k', R0402, 'C25900', '0402WGF4701TCE', 320, 185)
part('J8', 'Connector_Generic', 'Conn_01x03', 'SWITCH O/I/II', XH3, 'C157928', 'S3B-XH-A(LF)(SN)', 360, 230)
# Power flags for ERC
for i, (x, y) in enumerate([(20, 20), (35, 20), (50, 20), (65, 20), (80, 20), (95, 20), (110, 20)]):
    part(f'#FLG0{i+1}', 'power', 'PWR_FLAG', 'PWR_FLAG', '', '', '', x, y)

# ---------------------------------------------------------------------------
# Netlist: net -> list of (ref, pin number)
# ---------------------------------------------------------------------------
ESP_PIN = {}  # filled from library by pin name
N = {
 '+12V_IN': [('J1','1'),('D1','2'),('#FLG01','1')],
 '+12V':    [('D1','1'),('D2','2'),('C1','1'),('Q3','2'),('R9','1'),('#FLG02','1')],
 'VBUCK':   [('D2','1'),('D3','1'),('U1','3'),('C2','1'),('C3','1'),('C4','1'),('#FLG03','1')],
 'VBUS':    [('J2','A4'),('J2','A9'),('J2','B4'),('J2','B9'),('D3','2'),('U2','5'),('#FLG04','1')],
 'SW':      [('U1','5'),('C5','2'),('L1','1')],
 'BST':     [('U1','6'),('C5','1')],
 'FB':      [('U1','8'),('R1','2'),('R2','1')],
 '+3V3':    [('L1','2'),('R1','1'),('C6','1'),('C7','1'),('U3','3V3'),('C8','1'),('C9','1'),('C10','1'),
             ('R5','1'),('R12','1'),('R13','1'),('R14','1'),('R15','1'),('J6','3'),('J7','3'),('#FLG05','1')],
 'GND':     [('J1','2'),('C1','2'),('C2','2'),('C3','2'),('C4','2'),('U1','4'),('R2','2'),('C6','2'),('C7','2'),
             ('J2','A1'),('J2','A12'),('J2','B1'),('J2','B12'),('J2','S1'),('R3','2'),('R4','2'),('U2','2'),
             ('U3','GND'),('C8','2'),('C9','2'),('C10','2'),('C11','2'),('SW1','2'),('SW2','2'),('D4','1'),
             ('Q1','2'),('Q2','2'),('R8','2'),('R11','2'),('C12','2'),
             ('J3','1'),('J4','1'),('J5','1'),('J6','1'),('J7','1'),('J8','1'),('#FLG06','1')],
 'CC1':     [('J2','A5'),('R3','1')],
 'CC2':     [('J2','B5'),('R4','1')],
 'USB_DP':  [('J2','A6'),('J2','B6'),('U2','1'),('U2','6'),('U3','IO20')],
 'USB_DN':  [('J2','A7'),('J2','B7'),('U2','3'),('U2','4'),('U3','IO19')],
 'EN':      [('U3','EN'),('R5','2'),('C11','1'),('SW1','1')],
 'BOOT':    [('U3','IO0'),('SW2','1')],
 'LED':     [('U3','IO10'),('R6','1')],
 'LED_A':   [('R6','2'),('D4','2')],
 'ONEWIRE': [('U3','IO1'),('R15','2'),('J6','2'),('J7','2')],
 'PWM_GPIO':[('U3','IO2'),('R10','1')],
 'Q1_G':    [('R10','2'),('R11','1'),('Q1','1')],
 'FAN_PWM': [('Q1','3'),('J3','4'),('J4','4'),('J5','4')],
 'FANEN_GPIO':[('U3','IO4'),('R7','1')],
 'Q2_G':    [('R7','2'),('R8','1'),('Q2','1')],
 'PFET_G':  [('Q2','3'),('R9','2'),('Q3','1')],
 'FAN_12V': [('Q3','3'),('C12','1'),('J3','2'),('J4','2'),('J5','2'),('#FLG07','1')],
 'TACH1':   [('U3','IO5'),('R12','2'),('J3','3')],
 'TACH2':   [('U3','IO6'),('R13','2'),('J4','3')],
 'TACH3':   [('U3','IO7'),('R14','2'),('J5','3')],
 'SW_AUTO': [('U3','IO8'),('J8','2')],
 'SW_BOOST':[('U3','IO9'),('J8','3')],
}
NC = [('U1','1'), ('U1','2'), ('U1','7'), ('J2','A8'), ('J2','B8')]  # RT float = 500 kHz, EN float = on, PG unused, SBU unused

# ---------------------------------------------------------------------------
_libcache = {}
def libsyms(lib):
    if lib not in _libcache:
        _libcache[lib] = {s[1]: s for s in find(parse(open(LIB + lib + '.kicad_sym').read())[0], 'symbol')}
    return _libcache[lib]

def flat_symbol(lib, name):
    """Return the library symbol with 'extends' resolved, named lib:name."""
    s = libsyms(lib)[name]
    ext = find(s, 'extends')
    if ext:
        parent = flat_symbol(lib, ext[0][1])
        pname = ext[0][1]
        new = [x for x in parent if not (isinstance(x, list) and x[0] in ('property', 'symbol'))]
        new[1] = Str(f'{lib}:{name}')
        new += find(s, 'property')
        for sub in find(parent, 'symbol'):
            sub = list(sub); sub[1] = Str(sub[1].replace(pname.split(':')[-1], name, 1)); new.append(sub)
        return new
    s = list(s); s[1] = Str(f'{lib}:{name}')
    return s

def pins_of(symdef):
    out = []
    def walk(x):
        for i in x:
            if isinstance(i, list):
                if i[0] == 'pin':
                    at = find(i, 'at')[0]
                    out.append(dict(num=str(find(i, 'number')[0][1]), name=str(find(i, 'name')[0][1]),
                                    x=float(at[1]), y=float(at[2]), a=int(float(at[3])) if len(at) > 3 else 0))
                else:
                    walk(i)
    walk(symdef)
    return out

root_uuid = U()
lib_symbols = ['lib_symbols']
placed = []
labels = []
pinpos = {}
seen = set()
for ref, p in P.items():
    key = f"{p['lib']}:{p['sym']}"
    sd = flat_symbol(p['lib'], p['sym'])
    if key not in seen:
        lib_symbols.append(sd); seen.add(key)
    pins = pins_of(sd)
    for pn in pins:
        # library Y is up, schematic Y is down
        pinpos.setdefault(ref, {}).setdefault(pn['num'], []).append((p['x'] + pn['x'], p['y'] - pn['y'], pn['a'], pn['name']))
    ref_prop = ref
    props = [
        ['property', Str('Reference'), Str(ref), ['at', p['x'], p['y'] - 6, 0], ['effects', ['font', ['size', 1.27, 1.27]]]],
        ['property', Str('Value'), Str(p['val']), ['at', p['x'], p['y'] + 6, 0], ['effects', ['font', ['size', 1.27, 1.27]]]],
        ['property', Str('Footprint'), Str(p['fp']), ['at', p['x'], p['y'], 0], ['effects', ['font', ['size', 1.27, 1.27]], 'hide']],
        ['property', Str('Datasheet'), Str(''), ['at', p['x'], p['y'], 0], ['effects', ['font', ['size', 1.27, 1.27]], 'hide']],
        ['property', Str('LCSC'), Str(p['lcsc']), ['at', p['x'], p['y'], 0], ['effects', ['font', ['size', 1.27, 1.27]], 'hide']],
        ['property', Str('MPN'), Str(p['mpn']), ['at', p['x'], p['y'], 0], ['effects', ['font', ['size', 1.27, 1.27]], 'hide']],
    ]
    is_power = ref.startswith('#')
    s = ['symbol', ['lib_id', Str(key)], ['at', p['x'], p['y'], 0], ['unit', 1],
         ['in_bom', 'no' if is_power else 'yes'], ['on_board', 'no' if is_power else 'yes'], ['dnp', 'no'],
         ['uuid', U()]] + props
    for pn in sorted({x['num'] for x in pins}):
        s.append(['pin', Str(pn), ['uuid', U()]])
    s.append(['instances', ['project', Str('plinth-heater'), ['path', Str('/' + root_uuid), ['reference', Str(ref)], ['unit', 1]]]])
    placed.append(s)

# ESP pin names -> numbers (GND/3V3 have several pins)
def resolve(ref, pin):
    pp = pinpos[ref]
    if pin in pp:
        return [(pin, pp[pin])]
    hits = [(n, v) for n, v in pp.items() if v[0][3] == pin]
    if not hits:
        raise SystemExit(f'pin {ref}.{pin} not found')
    return hits

used = set()
for net, conns in N.items():
    for ref, pin in conns:
        for num, locs in resolve(ref, pin):
            if (ref, num) in used:
                raise SystemExit(f'{ref}.{num} on two nets')
            used.add((ref, num))
            for (x, y, a, _) in locs:
                la = {0: 180, 90: 270, 180: 0, 270: 90}[a % 360]
                labels.append(['label', Str(net), ['at', round(x, 2), round(y, 2), la],
                               ['fields_autoplaced'], ['effects', ['font', ['size', 1, 1]],
                               ['justify', 'right' if la == 0 else 'left' if la == 180 else 'left']], ['uuid', U()]])
for ref, pin in NC:
    for num, locs in resolve(ref, pin):
        used.add((ref, num))
        for (x, y, a, _) in locs:
            labels.append(['no_connect', ['at', round(x, 2), round(y, 2)], ['uuid', U()]])

# every pin must be connected or NC
unused = [(r, n, pinpos[r][n][0][3]) for r in pinpos for n in pinpos[r] if (r, n) not in used]
esp_unused = [u for u in unused if u[0] == 'U3']
other_unused = [u for u in unused if u[0] != 'U3']
if other_unused:
    raise SystemExit(f'unconnected pins: {other_unused}')
for r, n, nm in esp_unused:
    for (x, y, a, _) in pinpos[r][n]:
        labels.append(['no_connect', ['at', round(x, 2), round(y, 2)], ['uuid', U()]])

texts = [['text', Str('Kitchen Plinth Heater controller v2. Generated by pcb/tools/gen_schematic.py, edit the netlist there.'),
          ['at', 20, 280, 0], ['effects', ['font', ['size', 2, 2]], ['justify', 'left']], ['uuid', U()]]]
sch = ['kicad_sch', ['version', 20230121], ['generator', 'eeschema'], ['uuid', root_uuid], ['paper', 'A3'],
       ['title_block', ['title', Str('Kitchen Plinth Heater Controller')], ['rev', Str('2.0')],
        ['comment', 1, Str('ESP32-S3-MINI-1, 3x 4-pin PWM fans, 2x DS18B20')]],
       lib_symbols] + labels + texts + placed + [['sheet_instances', ['path', Str('/'), ['page', Str('1')]]]]
open(OUT, 'w').write(dump(sch) + '\n')
print('wrote', os.path.abspath(OUT), len(P), 'parts', len(N), 'nets')
