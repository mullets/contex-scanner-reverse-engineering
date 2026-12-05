#!/usr/bin/env python3
"""vt.py - dump a C++ vtable (list of code pointers) and the first debug string each method prints.

Usage: vt.py <image.bin> <rammap.pkl> <HEX vtable> [max entries]
"""
import sys, struct, pickle, bisect
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
BASE = 0x20000
b = open(sys.argv[1], 'rb').read(); ram = pickle.load(open(sys.argv[2], 'rb')); keys = sorted(ram)
def s(a):
    j = bisect.bisect_right(keys, a) - 1
    if j >= 0 and a < keys[j] + len(ram[keys[j]]): return ram[keys[j]][a - keys[j]:]
md = Cs(CS_ARCH_X86, CS_MODE_32)
vt = int(sys.argv[3], 16); n = int(sys.argv[4]) if len(sys.argv) > 4 else 64
for k in range(n):
    p = struct.unpack_from('<I', b, vt - BASE + 4 * k)[0]
    if not 0x420000 <= p < 0x4D6A9A: break
    t = p - 0x400000; strs = []
    for i in md.disasm(b[t - BASE:t - BASE + 0x400], t):
        if i.mnemonic == 'push' and i.op_str.startswith('0x'):
            x = s(int(i.op_str, 16))
            if x and len(x) > 5: strs.append(x.strip()[:40])
        if i.mnemonic == 'ret' or len(strs) >= 3: break
    print('[+%02X] HEX %X  %s' % (4 * k, t, ' | '.join(strs)))
