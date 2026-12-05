#!/usr/bin/env python3
"""regscan.py - list I/O accesses relative to the IM-board base port in a code range.

Usage: regscan.py <image.bin> <HEX start> <HEX end> [--detail]

Finds (a) `lea edx,[reg+disp]` / `mov dx,imm` followed within 6 instructions by in/out,
and (b) calls to the generic 32-bit register helpers (write = HEX B775C, read = HEX B778C)
with an immediate offset pushed just before. Port offset P maps to chip address P/2
(low 16 bits at P, high 16 bits at P+4). Output: offset, chip address, counts, sites.
"""
import sys, collections
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
BASE = 0x20000
WR, RD = 0xB775C, 0xB778C
b = open(sys.argv[1], 'rb').read(); lo = int(sys.argv[2], 16); hi = int(sys.argv[3], 16)
detail = '--detail' in sys.argv
md = Cs(CS_ARCH_X86, CS_MODE_32)
ins = list(md.disasm(b[lo - BASE:hi - BASE], lo))
acc = collections.defaultdict(lambda: collections.defaultdict(list))
for k, i in enumerate(ins):
    off = None
    if i.mnemonic == 'lea' and i.op_str.startswith('edx, [') and '+ 0x' in i.op_str and '*' not in i.op_str:
        off = int(i.op_str.split('+ 0x')[1].rstrip(']'), 16)
    elif i.mnemonic == 'mov' and i.op_str.startswith('dx, 0x'):
        off = int(i.op_str.split(', ')[1], 16)
    if off is not None and off < 0x1800:
        for j in ins[k + 1:k + 7]:
            if j.mnemonic in ('in', 'out') and 'dx' in j.op_str:
                w = '16' if 'ax' in j.op_str and 'eax' not in j.op_str else ('8' if 'al' in j.op_str else '32')
                acc[off][j.mnemonic + w].append(i.address); break
            if j.mnemonic in ('lea', 'call', 'ret') or (j.mnemonic == 'mov' and j.op_str.startswith(('dx', 'edx'))): break
    if i.mnemonic == 'call' and i.op_str.startswith('0x') and int(i.op_str, 16) in (WR, RD):
        t = int(i.op_str, 16)
        pushes = [x for x in ins[max(0, k - 6):k] if x.mnemonic == 'push']
        if pushes and pushes[-1].op_str.startswith(('0x', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9')):
            try:
                off = int(pushes[-1].op_str, 0)
                acc[off]['fn_wr' if t == WR else 'fn_rd'].append(i.address)
            except ValueError: pass
for off in sorted(acc):
    d = acc[off]
    line = '+%03X  chip %02Xh%s  ' % (off, (off & ~7) // 2, ' (hi word)' if off & 4 else '') + ' '.join('%s:%d' % (k, len(v)) for k, v in sorted(d.items()))
    if detail: line += '   @ ' + ' '.join('%X' % a for v in d.values() for a in v[:12])
    print(line)
