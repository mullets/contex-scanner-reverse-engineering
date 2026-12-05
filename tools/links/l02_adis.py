#!/usr/bin/env python3
"""l02_adis.py <fw.bin> <rammap.pkl> <start hex> <len hex> [--io]
Annotated 32-bit disassembly of the flat firmware image (file-map address = offset + 0x20000).
Annotates pushes/moves of RAM addresses with the initialised-RAM string found there, and names 386EX ports.
--io : print only lines that touch I/O ports, calls, compares/tests, and string pushes (compact view).
No firmware bytes are stored in this script; paths are arguments."""
import sys, pickle, bisect, re
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
BASE = 0x20000
P386 = {0xF860:'P1PIN',0xF862:'P1LTC',0xF864:'P1DIR',0xF868:'P2PIN',0xF86A:'P2LTC',0xF86C:'P2DIR',
        0xF870:'P3PIN',0xF872:'P3LTC',0xF874:'P3DIR',0xF820:'P1CFG',0xF822:'P2CFG',0xF824:'P3CFG',
        0xF0A0:'PICs',0xF0A1:'PICs.mask',0xF020:'PICm',0xF021:'PICm.mask',0xF4F8:'SIO0.dat',0xF4FD:'SIO0.LSR',
        0xF8F8:'SIO1.dat',0xF8FD:'SIO1.LSR',0xF834:'TMRCFG',0xF832:'INTCFG'}
def main():
    b = open(sys.argv[1],'rb').read(); ram = pickle.load(open(sys.argv[2],'rb'))
    start = int(sys.argv[3],16); ln = int(sys.argv[4],16); io = '--io' in sys.argv
    keys = sorted(ram)
    def s(a):
        j = bisect.bisect_right(keys,a)-1
        if j>=0 and a < keys[j]+len(ram[keys[j]]): return ram[keys[j]][a-keys[j]:]
        return None
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    for i in md.disasm(b[start-BASE:start-BASE+ln], start):
        note = ''
        for m in re.finditer(r'0x([0-9a-f]+)', i.op_str):
            v = int(m.group(1),16)
            if v in P386: note += ' ; '+P386[v]
            elif 0x400 <= v < 0x22000 and i.mnemonic in ('push','mov','lea'):
                x = s(v)
                if x and len(x) > 3: note += ' ; "%s"' % x[:70].replace('\n','\\n').replace('\r','')
        line = '%06X  %s %s%s' % (i.address, i.mnemonic, i.op_str, note)
        if io:
            keep = i.mnemonic in ('in','out','call','test','cmp','and','or','ret','shr','sar','shl','bt','xor') or 'dx' in i.op_str or note or i.mnemonic.startswith('j')
            if not keep: continue
        print(line)
main()
