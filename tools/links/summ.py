#!/usr/bin/env python3
"""summ.py - condensed listing of a code range: keeps calls, debug strings, compares, branches,
port I/O and references to the 1394 driver constant table (resolved to chip register / TI bit),
drops the register-shuffling boilerplate.

Usage: summ.py <image.bin> <rammap.pkl> <HEX start> <HEX end> [<HEX table lo> <HEX table hi>]
"""
import sys, re, struct, pickle, bisect
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
BASE = 0x20000
b = open(sys.argv[1], 'rb').read(); ram = pickle.load(open(sys.argv[2], 'rb')); keys = sorted(ram)
lo = int(sys.argv[3], 16); hi = int(sys.argv[4], 16)
tlo = int(sys.argv[5], 16) if len(sys.argv) > 5 else 0xD4DD8
thi = int(sys.argv[6], 16) if len(sys.argv) > 6 else 0xD5100
def s(a):
    j = bisect.bisect_right(keys, a) - 1
    if j >= 0 and a < keys[j] + len(ram[keys[j]]): return ram[keys[j]][a - keys[j]:]
def bits(d): return ','.join(str(31 - k) for k in range(31, -1, -1) if d >> k & 1)
md = Cs(CS_ARCH_X86, CS_MODE_32)
for i in md.disasm(b[lo - BASE:hi - BASE], lo):
    m, o = i.mnemonic, i.op_str; note = ''
    c = re.search(r'(word|dword) ptr \[0x(4d[0-9a-f]{4})\]', o)
    if c and tlo <= int(c.group(2), 16) - 0x400000 < thi:
        a = int(c.group(2), 16) - 0x400000
        if c.group(1) == 'word':
            w = struct.unpack_from('<H', b, a - BASE)[0]; note = 'REG %02Xh (port +%03X)' % (w // 2, w)
        else:
            d = struct.unpack_from('<I', b, a - BASE)[0]; note = 'MASK %08X (TI bits %s)' % (d, bits(d))
        print('%06X  %-6s %-40s ; %s' % (i.address, m, o, note)); continue
    keep = m in ('call', 'ret', 'in', 'out', 'cmp', 'test', 'not') or m.startswith('j') or m in ('or', 'and', 'xor') and '0x' in o
    if m == 'push' and o.startswith('0x'):
        x = s(int(o, 16))
        if x and len(x) > 3: note = '"%s"' % x[:70].replace('\n', '\\n'); keep = True
        else: keep = True
    if m == 'push' and re.fullmatch(r'-?\d+', o): keep = True
    if m == 'mov' and re.search(r', (0x[0-9a-f]+|\d+)$', o): keep = True
    if m == 'lea' and 'edx' in o.split(',')[0] and '+ 0x' in o: keep = True
    if m == 'mov' and ('[ebp + 8]' in o or '[ebp + 0xc]' in o or '[ebp + 0x10]' in o or '[ebp + 0x14]' in o): keep = True
    if keep: print('%06X  %-6s %-40s%s' % (i.address, m, o, (' ; ' + note) if note else ''))
