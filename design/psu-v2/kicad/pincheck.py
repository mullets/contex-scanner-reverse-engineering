# Confere, para cada peça, se os números de pino do símbolo batem com os pads do footprint.
import re, sys, os
sys.path.insert(0, '.')
import importlib.util
spec = importlib.util.spec_from_file_location('g', 'gen.py')
src = open('gen.py').read().split('# ======================= escrita')[0]
ns = {}
exec(compile(src, 'gen.py', 'exec'), ns)
from libtools import pins
FPDIR = '/usr/share/kicad/footprints'
bad = 0
seen = set()
for p in ns['parts']:
    if p['lib'] == 'power' or p['sym'] in ('MountingHole',): continue
    fp = p['fp'] or ns['default_fp'](p['lib'], p['sym'])
    if not fp:
        print('SEM FOOTPRINT', p['ref'], p['sym']); bad += 1; continue
    key = (p['ref'])
    if key in seen: continue
    seen.add(key)
    lib, name = fp.split(':')
    path = f'{FPDIR}/{lib}.pretty/{name}.kicad_mod'
    if not os.path.exists(path):
        print('FOOTPRINT INEXISTENTE', p['ref'], fp); bad += 1; continue
    t = open(path).read()
    pads = set(a or b for a, b in re.findall(r'\(pad (?:"([^"]*)"|([^\s"]+))', t)) - {''}
    spins = set(q['num'] for q in pins(p['lib'], p['sym']))
    if pads != spins:
        extra_pads = pads - spins; extra_pins = spins - pads
        print(f"DIVERGE {p['ref']:6} {p['sym']:22} {fp.split(':')[1][:40]:40} pads sem pino={sorted(extra_pads)} pinos sem pad={sorted(extra_pins)}")
        bad += 1
print('problemas:', bad)
