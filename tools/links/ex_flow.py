#!/usr/bin/env python3
"""Disassemble a range and resolve `push imm32` / `mov reg,imm32` operands that
point into the firmware's initialised-RAM string map (a pickle: {ram_addr: str}),
plus annotate Intel386 EX register ports.  Only the first 60 characters of a
string are shown (identification, not reproduction).

usage: ex_flow.py <image.bin> <base_hex> <rammap.pkl> <start_hex> <len_hex>
Run with `python3 -I`.
"""
import sys, pickle, bisect, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
from ex_disasm import REG

def main():
    path, base, pkl, start, ln = sys.argv[1], int(sys.argv[2], 16), sys.argv[3], int(sys.argv[4], 16), int(sys.argv[5], 16)
    ram = pickle.load(open(pkl, 'rb'))
    keys = sorted(ram)
    def s(a):
        j = bisect.bisect_right(keys, a) - 1
        if j >= 0 and a < keys[j] + len(ram[keys[j]]):
            return ram[keys[j]][a - keys[j]:]
        return None
    with open(path, 'rb') as f:
        f.seek(start - base)
        code = f.read(ln)
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    for i in md.disasm(code, start):
        note = ''
        parts = i.op_str.split(', ')
        tok = parts[-1]
        if tok.startswith('0x'):
            try:
                v = int(tok, 16)
                if i.mnemonic == 'mov' and parts[0] in ('dx', 'edx') and v in REG:
                    note = '   ; ' + REG[v]
                elif i.mnemonic in ('push', 'mov') and v > 0x400:
                    t = s(v)
                    if t:
                        note = '   ; "' + t[:60].replace('\n', '\\n').replace('\r', '\\r') + '"'
            except ValueError:
                pass
        print('%06X  %s %s%s' % (i.address, i.mnemonic, i.op_str, note))

if __name__ == '__main__':
    main()
