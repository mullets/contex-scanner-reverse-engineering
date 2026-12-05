#!/usr/bin/env python3
"""List every `mov dx,imm16` / `mov edx,imm32` that loads a given I/O port
number in a flat x86-32 image, and print the instructions that follow
(to see the IN/OUT and the bit operations applied).

usage: ex_portsites.py <image.bin> <base_hex> <code_end_hex> <n_insn> <port_hex> [port_hex ...]
  code_end_hex = map address where code ends (scan limit)
Run with `python3 -I`.
"""
import sys, re
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

def main():
    path, base, end, n = sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3], 16), int(sys.argv[4])
    ports = [int(x, 16) for x in sys.argv[5:]]
    b = open(path, 'rb').read()[:end - base]
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    for p in ports:
        lo = bytes([p & 0xFF, p >> 8])
        sites = [m.start() for m in re.finditer(re.escape(b'\x66\xBA' + lo), b)]
        sites += [m.start() for m in re.finditer(re.escape(b'\xBA' + lo + b'\x00\x00'), b) if b[m.start() - 1] != 0x66]
        for s in sorted(sites):
            print('== port %04X @ %06X' % (p, base + s))
            k = 0
            for i in md.disasm(b[s:s + 16 * n], base + s):
                print('   %06X  %s %s' % (i.address, i.mnemonic, i.op_str))
                k += 1
                if k >= n or i.mnemonic in ('ret', 'jmp'):
                    break

if __name__ == '__main__':
    main()
