#!/usr/bin/env python3
"""Summarise the bit operations (and/or/test immediates) applied right after
each load of a given I/O port number, to build a per-bit usage table of an
external register.

usage: ex_bitops.py <image.bin> <base_hex> <code_end_hex> <port_hex> [n_insn=8]
Run with `python3 -I`.
"""
import sys, re, collections
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

def main():
    path, base, end, port = sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3], 16), int(sys.argv[4], 16)
    n = int(sys.argv[5]) if len(sys.argv) > 5 else 8
    b = open(path, 'rb').read()[:end - base]
    lo = bytes([port & 0xFF, port >> 8])
    sites = [m.start() for m in re.finditer(re.escape(b'\x66\xBA' + lo), b)]
    sites += [m.start() for m in re.finditer(re.escape(b'\xBA' + lo + b'\x00\x00'), b) if b[m.start() - 1] != 0x66]
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    ops = collections.defaultdict(list)
    for s in sorted(sites):
        k = 0
        for i in md.disasm(b[s:s + 16 * n], base + s):
            k += 1
            if k > n or i.mnemonic in ('ret', 'jmp', 'call'):
                break
            if k > 1 and i.mnemonic == 'mov' and i.op_str.split(', ')[0] in ('dx', 'edx'):
                break
            if i.mnemonic in ('and', 'or', 'test', 'shr', 'sar', 'xor') and i.op_str.split(', ')[0] in ('al', 'ah', 'ax', 'eax'):
                ops['%s %s' % (i.mnemonic, i.op_str)].append(base + s)
    for key in sorted(ops):
        a = ops[key]
        print('%-22s n=%2d  %s' % (key, len(a), ' '.join('%X' % x for x in a[:8])))

if __name__ == '__main__':
    main()
