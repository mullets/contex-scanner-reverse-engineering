#!/usr/bin/env python3
"""Rebuild the initialised-RAM image from the load records in the flat image
and decode the panel-LED blink table used by the 'pbl' task.

usage: l04_ramimg.py <flat.bin> blink [table_ram_hex=11c8c]
       l04_ramimg.py <flat.bin> dword <ram_hex> [count]

Load record format (as used by the other tools in this repo):
  06 <addr:4 LE> <len:2 LE> <data>
Only derived values (durations, masks) are printed, never raw firmware dumps.
"""
import sys, struct

def load(path):
    b = open(path, 'rb').read()
    mem = {}
    i = 0xA0000; n = len(b)
    while i < n - 8:
        if b[i] == 6:
            addr, ln = struct.unpack_from('<IH', b, i + 1)
            if addr < 0x200000 and 0 < ln <= 0x8000 and i + 7 + ln < n and b[i + 7 + ln] in (4, 6):
                for k in range(ln):
                    mem[addr + k] = b[i + 7 + k]
                i += 7 + ln
                continue
        i += 1
    return b, mem

def rd(mem, a, n):
    return bytes(mem.get(a + k, 0) for k in range(n))

NAMES = {3: 'ERR_GENERAL', 4: 'ERR_LIN_CAMERA_A', 5: 'ERR_LIN_CAMERA_B',
         6: 'ERR_LIN_CAMERA_C', 7: 'ERR_LIN_CAMERA_D', 8: 'ERR_LIN_CAMERA_E',
         9: 'ERR_LIN_CAMERA_F', 10: 'ERR_SUA', 11: 'ERR_CB', 12: 'ERR_KBD_ID',
         13: 'ERR_IM', 14: 'PBL_MDA', 15: 'ERR_SMC', 16: 'PBL_ACS_POWERDWN',
         17: 'PBL_SELFTEST', 18: 'ERR_STOP'}

def main():
    b, mem = load(sys.argv[1])
    if sys.argv[2] == 'dword':
        a = int(sys.argv[3], 16); c = int(sys.argv[4]) if len(sys.argv) > 4 else 1
        for k in range(c):
            print('%06X: %08X' % (a + 4 * k, struct.unpack('<I', rd(mem, a + 4 * k, 4))[0]))
        return
    base = int(sys.argv[3], 16) if len(sys.argv) > 3 else 0x11c8c
    for cls in range(0, 19):
        steps = []
        for st in range(17):
            a = base + (cls * 17 + st) * 12
            dur, on, mask = struct.unpack('<IIH', rd(mem, a, 10))
            if mask == 0 and st > 0:
                break
            steps.append('%s%02X/%dms' % ('+' if on else '-', mask, dur // 1000))
        print('class %2d %-18s %s' % (cls, NAMES.get(cls, ''), ' '.join(steps)))

if __name__ == '__main__':
    main()
