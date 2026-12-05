#!/usr/bin/env python3
"""regconst.py - resolve the dfi driver's constant table of chip register offsets / bit masks.

Usage: regconst.py <image.bin> <HEX code start> <HEX code end> [<HEX table lo> <HEX table hi>]

The 1394 driver keeps port offsets (16-bit) and bit masks (32-bit) as constants in the
image (default table HEX D4DD8..D5040). This lists every constant referenced from the
code range, classifying it as a port OFFSET when it is loaded as a 16-bit value
(`mov r16,[const]`), else as a MASK. Chip address = port offset / 2.
"""
import sys, re, struct, collections
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
BASE = 0x20000
b = open(sys.argv[1], 'rb').read(); lo = int(sys.argv[2], 16); hi = int(sys.argv[3], 16)
tlo = int(sys.argv[4], 16) if len(sys.argv) > 4 else 0xD4DD8
thi = int(sys.argv[5], 16) if len(sys.argv) > 5 else 0xD5040
md = Cs(CS_ARCH_X86, CS_MODE_32)
use = collections.defaultdict(lambda: [0, 0, []])
for i in md.disasm(b[lo - BASE:hi - BASE], lo):
    for m in re.finditer(r'(word|dword|byte) ptr \[0x([0-9a-f]+)\]', i.op_str):
        a = int(m.group(2), 16) - 0x400000
        if tlo <= a < thi:
            u = use[a]; u[0 if m.group(1) == 'word' else 1] += 1; u[2].append(i.address)
for a in sorted(use):
    w, d = struct.unpack_from('<H', b, a - BASE)[0], struct.unpack_from('<I', b, a - BASE)[0]
    u = use[a]
    if u[0] and not u[1]: print('%X OFFSET +%03X -> chip %02Xh   n=%d  first@%X' % (a, w, w // 2, u[0], u[2][0]))
    else: print('%X MASK   %08X (TI bit %s)  n=%d  first@%X' % (a, d, ','.join(str(31 - k) for k in range(31, -1, -1) if d >> k & 1) if bin(d).count('1') <= 4 else 'multi', u[0] + u[1], u[2][0]))
