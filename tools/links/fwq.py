#!/usr/bin/env python3
"""fwq.py - small query tool for the flat firmware image (static analysis only).

Usage:
  fwq.py <image.bin> <rammap.pkl> dis   <HEX start> <len hex>     annotated disassembly
  fwq.py <image.bin> <rammap.pkl> func  <HEX start> [max hex]     disassemble until first ret after last forward branch
  fwq.py <image.bin> <rammap.pkl> calls <HEX target>              list direct callers (E8 rel32)
  fwq.py <image.bin> <rammap.pkl> imm   <hex value> [...]         find 32-bit immediates in the code area
  fwq.py <image.bin> <rammap.pkl> str   <regex>                   find RAM strings and code references to them
  fwq.py <image.bin> <rammap.pkl> dump  <HEX start> <len hex>     hex dump (dwords shown too)

Conventions: HEX = file-map address, file offset = HEX - 0x20000, VA = 0x400000 + HEX.
Image and RAM-map paths are arguments; nothing is written.
"""
import sys, struct, pickle, bisect, re
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
BASE = 0x20000
CODE_END = 0xD6A9A

def load(img, rm):
    b = open(img, 'rb').read()
    ram = pickle.load(open(rm, 'rb'))
    return b, ram

class Strs:
    def __init__(self, ram):
        self.ram = ram; self.keys = sorted(ram)
    def get(self, a):
        if a in self.ram: return self.ram[a]
        j = bisect.bisect_right(self.keys, a) - 1
        if j >= 0:
            k = self.keys[j]
            if a < k + len(self.ram[k]): return self.ram[k][a - k:]
        return None

def annotate(i, S):
    out = []
    for m in re.finditer(r'0x([0-9a-f]+)', i.op_str):
        v = int(m.group(1), 16)
        if 0x400 <= v < 0x200000:
            s = S.get(v)
            if s and len(s) >= 4: out.append('"%s"' % s[:60].replace('\n', '\\n').replace('\r', '\\r'))
        if 0x420000 <= v < 0x4F7000: out.append('->HEX %X' % (v - 0x400000))
    return ('   ; ' + ' '.join(out)) if out else ''

def dis(b, S, start, ln, stop_func=False):
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    far = start
    for i in md.disasm(b[start - BASE:start - BASE + ln], start):
        print('%06X  %-7s %s%s' % (i.address, i.mnemonic, i.op_str, annotate(i, S)))
        if stop_func:
            if i.mnemonic.startswith('j') and i.op_str.startswith('0x'):
                t = int(i.op_str, 16)
                if t > far: far = t
            if i.mnemonic in ('ret', 'retn') and i.address >= far: break

def main():
    if len(sys.argv) < 4: print(__doc__); return
    b, ram = load(sys.argv[1], sys.argv[2]); S = Strs(ram); cmd = sys.argv[3]; a = sys.argv[4:]
    if cmd == 'dis': dis(b, S, int(a[0], 16), int(a[1], 16))
    elif cmd == 'func': dis(b, S, int(a[0], 16), int(a[1], 16) if len(a) > 1 else 0x1000, True)
    elif cmd == 'calls':
        t = int(a[0], 16); r = []
        for i in range(min(len(b), CODE_END - BASE) - 5):
            if b[i] == 0xE8 and BASE + i + 5 + struct.unpack_from('<i', b, i + 1)[0] == t: r.append(BASE + i)
        print('callers of %X:' % t, ' '.join('%X' % x for x in r))
    elif cmd == 'imm':
        code = b[:CODE_END - BASE]
        for t in a:
            v = struct.pack('<I', int(t, 16)); r = []; i = code.find(v)
            while i != -1: r.append(BASE + i); i = code.find(v, i + 1)
            print(t, ' '.join('%X' % x for x in r))
    elif cmd == 'str':
        rx = re.compile(a[0]); code = b[:CODE_END - BASE]
        for k in S.keys:
            if rx.search(ram[k]):
                v = struct.pack('<I', k); r = []; i = code.find(v)
                while i != -1: r.append(BASE + i); i = code.find(v, i + 1)
                print('%06X %-60r refs: %s' % (k, ram[k][:60], ' '.join('%X' % x for x in r)))
    elif cmd == 'dump':
        st = int(a[0], 16); n = int(a[1], 16)
        for o in range(0, n, 16):
            c = b[st - BASE + o: st - BASE + o + 16]
            print('%06X  %-48s %s' % (st + o, ' '.join('%02x' % x for x in c), ''.join(chr(x) if 32 <= x < 127 else '.' for x in c)))
main()
