#!/usr/bin/env python3
"""l02_pbl_table.py <fw.bin>
Dumps (as decoded numbers/names only) the tables used by the LED task 'pbl' (entry file-map 0x45DCC):
  - mail name table  (VA 0x4CC59C, 17-byte entries)
  - jump index/jump table for mails 3..0x2E (0x446248 / 0x4461D8)
  - blink pattern table in initialised RAM at 0x11C8C (17 steps x 12 bytes per class: time, on/off, mask)
RAM image is rebuilt from the load records (06 <addr:4> <len:2> <data>) found after the code."""
import sys, struct
BASE = 0x20000
b = open(sys.argv[1],'rb').read()
def va(a): return a - 0x400000 - BASE
ram = {}
i = 0xA0000; n = len(b)
while i < n-8:
    if b[i] == 6:
        addr, ln = struct.unpack_from('<IH', b, i+1)
        if addr < 0x200000 and 0 < ln <= 0x8000 and i+7+ln < n and b[i+7+ln] in (4,6):
            for k in range(ln): ram[addr+k] = b[i+7+k]
            i += 7+ln; continue
    i += 1
def r32(a): return sum(ram.get(a+k,0) << (8*k) for k in range(4))
names = []
for m in range(0x30):
    o = va(0x4CC59C + 17*m); s = b[o:o+17].split(b'\0')[0].decode('latin1'); names.append(s)
print('mail  name              handler(file-map)')
for m in range(0x30):
    h = ''
    if 3 <= m <= 0x2E:
        idx = b[va(0x446248 + m - 3)]; h = '%06X' % (struct.unpack_from('<I', b, va(0x4461D8 + 4*idx))[0] - 0x400000)
    print('%02X    %-17s %s' % (m, names[m], h))
print('\nblink patterns (class = mail number < 0x12): steps of (time, set?, mask)')
for c in range(0x12):
    steps = []
    for st in range(17):
        a = 0x11C8C + 12*(17*c + st)
        t, f, mk = r32(a), r32(a+4), r32(a+8)
        steps.append((t, f, mk))
        if mk == 0 and st > 0: break
    if any(mk for _,_,mk in steps):
        print('%02X %-17s %s' % (c, names[c], ' '.join('%d:%s%02X' % (t//1000, '+' if f else '-', mk & 0xFFFF) for t,f,mk in steps)))
