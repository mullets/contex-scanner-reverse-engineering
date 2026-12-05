#!/usr/bin/env python3
"""Annotated disassembly of a range of the flat firmware image.

usage: l04_adis.py <flat.bin> <rammap.pkl> <start_hex> <len_hex> [--base 0x20000]

Addresses are "HEX" (file-map) addresses: file offset = HEX - base.
Immediate operands that match a RAM string (from the load-record string map)
are annotated, as are a few 386EX internal ports.  Output is derived text
only; no firmware bytes are printed.
"""
import sys, pickle, bisect, re
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

PORTS = {0xf872: 'P3LTC', 0xf874: 'P3DIR', 0xf824: 'P3CFG', 0xf870: 'P3PIN',
         0xf860: 'P1PIN', 0xf86a: 'P2LTC', 0xf8fd: 'SIO1.LSR', 0xf8f8: 'SIO1.dat',
         0xf021: 'PICm.mask'}

def main():
    a = sys.argv[1:]
    base = 0x20000
    if '--base' in a:
        k = a.index('--base')
        base = int(a[k + 1], 16)
        del a[k:k + 2]
    b = open(a[0], 'rb').read()
    ram = pickle.load(open(a[1], 'rb'))
    keys = sorted(ram)
    start = int(a[2], 16)
    ln = int(a[3], 16)

    def s(v):
        if v in ram:
            return ram[v]
        j = bisect.bisect_right(keys, v) - 1
        if j >= 0 and v < keys[j] + len(ram[keys[j]]) and v - keys[j] < 4:
            return ram[keys[j]][v - keys[j]:]
        return None

    md = Cs(CS_ARCH_X86, CS_MODE_32)
    for i in md.disasm(b[start - base:start - base + ln], start):
        note = ''
        if not (i.mnemonic == 'call' or i.mnemonic.startswith('j')):
            for m in re.finditer(r'0x([0-9a-f]+)', i.op_str):
                v = int(m.group(1), 16)
                if v in PORTS:
                    note = ' ; ' + PORTS[v]
                    continue
                x = s(v)
                if x and len(x) > 3 and v > 0x7000:
                    note = ' ; "%s"' % x[:70].replace('\n', '\\n').replace('\r', '\\r')
        print('%06X  %s %s%s' % (i.address, i.mnemonic, i.op_str, note))

if __name__ == '__main__':
    main()
