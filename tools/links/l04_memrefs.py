#!/usr/bin/env python3
"""Find instructions that reference an absolute RAM address (disp32/moffs32).

usage: l04_memrefs.py <flat.bin> <addr_hex> [--base 0x20000] [--writes]

Scans for the 4-byte little-endian address and tries to decode an
instruction ending/containing it by backing up 1..6 bytes.  Prints HEX
address and the decoded instruction (best effort, may include false hits).
"""
import sys, struct
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

def main():
    b = open(sys.argv[1], 'rb').read()
    addr = int(sys.argv[2], 16)
    base = 0x20000
    if '--base' in sys.argv:
        base = int(sys.argv[sys.argv.index('--base') + 1], 16)
    wr = '--writes' in sys.argv
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    pat = struct.pack('<I', addr)
    tag = '[0x%x]' % addr
    i = b.find(pat)
    while i >= 0:
        for back in range(1, 7):
            s = i - back
            ins = next(md.disasm(b[s:s + 16], base + s), None)
            if ins and tag in ins.op_str and s + ins.size >= i + 4:
                dst = ins.op_str.split(',')[0]
                is_w = tag in dst and ins.mnemonic not in ('cmp', 'test', 'push')
                if not wr or is_w:
                    print('%06X  %s %s' % (ins.address, ins.mnemonic, ins.op_str))
                break
        i = b.find(pat, i + 1)

if __name__ == '__main__':
    main()
