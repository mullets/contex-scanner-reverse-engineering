#!/usr/bin/env python3
"""Disassemble a range of a flat 32-bit (or 16-bit) x86 image.

usage: dis32.py IMAGE BASE_HEX START_HEX LEN_HEX [16]
  IMAGE     flat binary (e.g. the image rebuilt from the .fir package)
  BASE_HEX  address of the first byte of IMAGE in the chosen address map
  START_HEX first address to disassemble (same map)
  LEN_HEX   number of bytes
  16        optional: decode as 16-bit code
Read-only; prints to stdout. Requires capstone.
"""
import sys
from capstone import Cs, CS_ARCH_X86, CS_MODE_32, CS_MODE_16

def main():
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    path, base, start, ln = sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3], 16), int(sys.argv[4], 16)
    mode = CS_MODE_16 if len(sys.argv) > 5 and sys.argv[5] == '16' else CS_MODE_32
    data = open(path, 'rb').read()
    md = Cs(CS_ARCH_X86, mode)
    md.skipdata = True
    for i in md.disasm(data[start - base:start - base + ln], start):
        print('%06X  %s %s' % (i.address, i.mnemonic, i.op_str))

if __name__ == '__main__':
    main()
