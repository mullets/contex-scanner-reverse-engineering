#!/usr/bin/env python3
"""Find references to a 32-bit constant (string address, variable, routine VA).

usage: xref_imm.py IMAGE BASE_HEX VALUE_HEX [VALUE_HEX ...]
       xref_imm.py IMAGE BASE_HEX --str ROMINIT_LIST_HEX TEXT [TEXT ...]

First form: prints every map address where the little-endian dword occurs,
with the preceding opcode byte (68 = push imm32, A1/A3 = mov eax,[m]/[m],eax,
E8 is NOT covered: relative calls need callers.py-style scanning).
Second form: finds initialised-RAM strings containing TEXT (via raminit),
then lists the code references to each string's RAM address.
Raw byte scan; confirm hits by disassembly.  Read-only.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from raminit import unpack  # noqa: E402

def refs(data, base, value):
    pat = struct.pack('<I', value)
    out = []; i = data.find(pat)
    while i >= 0:
        out.append((base + i, data[i - 1] if i else 0))
        i = data.find(pat, i + 1)
    return out

def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    data = open(sys.argv[1], 'rb').read(); base = int(sys.argv[2], 16)
    if sys.argv[3] == '--str':
        ram, _, _ = unpack(data, int(sys.argv[4], 16) - base)
        lo, hi = min(ram), max(ram)
        blob = bytes(ram.get(a, 0) for a in range(lo, hi + 1))
        for text in sys.argv[5:]:
            t = text.encode('latin-1'); i = blob.find(t)
            while i >= 0:
                s = i
                while s > 0 and blob[s - 1] != 0:
                    s -= 1
                e = blob.find(b'\0', i)
                addr = lo + s
                r = refs(data, base, addr)
                print('%06X %r' % (addr, blob[s:e].decode('latin-1')[:100]))
                print('        refs: ' + (' '.join('%X(%02X)' % x for x in r) or 'none (may be reached via a table)'))
                i = blob.find(t, e)
    else:
        for v in sys.argv[3:]:
            r = refs(data, base, int(v, 16))
            print('%s: %s' % (v, ' '.join('%X(%02X)' % x for x in r) or 'none'))

if __name__ == '__main__':
    main()
