#!/usr/bin/env python3
"""Find every `call rel32` to a target in a flat x86-32 image and show the
instructions just before each call (to recover pushed arguments such as an
interrupt vector number).

usage: ex_callers.py <image.bin> <base_hex> <code_end_hex> <target_hex> [bytes_before=40]
Run with `python3 -I`.
"""
import sys, struct
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

def main():
    path, base, end, tgt = sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3], 16), int(sys.argv[4], 16)
    back = int(sys.argv[5]) if len(sys.argv) > 5 else 40
    b = open(path, 'rb').read()[:end - base]
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    i = b.find(b'\xE8')
    while i != -1:
        rel = struct.unpack_from('<i', b, i + 1)[0] if i + 5 <= len(b) else None
        if rel is not None and base + i + 5 + rel == tgt:
            print('== call @ %06X' % (base + i))
            # try several start offsets until the linear sweep lands exactly on the call
            for s in range(i - back, i):
                ins = list(md.disasm(b[s:i + 5], base + s))
                if ins and ins[-1].address == base + i and ins[-1].mnemonic == 'call':
                    for x in ins[-8:]:
                        print('   %06X  %s %s' % (x.address, x.mnemonic, x.op_str))
                    break
        i = b.find(b'\xE8', i + 1)

if __name__ == '__main__':
    main()
