#!/usr/bin/env python3
"""Disassemble a range and annotate immediates that point to initialised-RAM
strings (unpacked with raminit) and well-known Intel386 EX register ports.

usage: dis_annot.py IMAGE BASE_HEX ROMINIT_LIST_HEX START_HEX LEN_HEX
Read-only; prints to stdout.
"""
import os
import re
import sys
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from raminit import unpack  # noqa: E402

PORTS = {0x92: 'PORT92', 0xF020: 'ICW/OCW master', 0xF021: 'master mask', 0xF0A0: 'slave PIC', 0xF0A1: 'slave mask',
         0xF4C0: 'WDTRLDH', 0xF4C2: 'WDTRLDL', 0xF4C4: 'WDTCNTH', 0xF4C6: 'WDTCNTL', 0xF4C8: 'WDTRLD(clear)', 0xF4CA: 'WDTSTATUS',
         0xF4F8: 'SIO0 RBR/TBR/DLL', 0xF4F9: 'SIO0 IER/DLH', 0xF4FA: 'SIO0 IIR', 0xF4FB: 'SIO0 LCR', 0xF4FC: 'SIO0 MCR', 0xF4FD: 'SIO0 LSR', 0xF4FE: 'SIO0 MSR',
         0xF8F8: 'SIO1 RBR/TBR/DLL', 0xF8F9: 'SIO1 IER/DLH', 0xF8FA: 'SIO1 IIR', 0xF8FB: 'SIO1 LCR', 0xF8FC: 'SIO1 MCR', 0xF8FD: 'SIO1 LSR', 0xF8FE: 'SIO1 MSR',
         0xF800: 'PWRCON', 0xF804: 'CLKPRS', 0xF820: 'P1CFG', 0xF822: 'P2CFG', 0xF824: 'P3CFG', 0xF826: 'PINCFG',
         0xF830: 'DMACFG', 0xF832: 'INTCFG', 0xF834: 'TMRCFG', 0xF836: 'SIOCFG',
         0xF860: 'P1PIN', 0xF862: 'P1LTC', 0xF864: 'P1DIR', 0xF868: 'P2PIN', 0xF86A: 'P2LTC', 0xF86C: 'P2DIR',
         0xF870: 'P3PIN', 0xF872: 'P3LTC', 0xF874: 'P3DIR'}

def main():
    if len(sys.argv) < 6:
        sys.exit(__doc__)
    data = open(sys.argv[1], 'rb').read(); base = int(sys.argv[2], 16)
    ram, _, _ = unpack(data, int(sys.argv[3], 16) - base)
    start, ln = int(sys.argv[4], 16), int(sys.argv[5], 16)
    md = Cs(CS_ARCH_X86, CS_MODE_32); md.skipdata = True
    for i in md.disasm(data[start - base:start - base + ln], start):
        note = ''
        if i.mnemonic == 'push':
            try:
                v = int(i.op_str, 16)
            except ValueError:
                v = None
            if v is not None and v in ram and 0x20 <= ram[v] < 0x7F or (v in ram and ram[v] in (10, 13)):
                s = bytearray(); a = v
                while a in ram and ram[a] and len(s) < 70:
                    s.append(ram[a]); a += 1
                if len(s) >= 3:
                    note = '   ; ' + repr(s.decode('latin-1'))
        m = re.match(r'(dx|edx), (0x[0-9a-f]+)$', i.op_str)
        if i.mnemonic == 'mov' and m and int(m.group(2), 16) in PORTS:
            note = '   ; ' + PORTS[int(m.group(2), 16)]
        print('%06X  %s %s%s' % (i.address, i.mnemonic, i.op_str, note))

if __name__ == '__main__':
    main()
