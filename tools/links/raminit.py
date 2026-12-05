#!/usr/bin/env python3
"""Rebuild the initialised-RAM image that the start-up code unpacks from the
ROMINIT record list, then print strings or bytes at RAM addresses.

usage: raminit.py IMAGE BASE_HEX LIST_HEX s ADDR_HEX [ADDR_HEX ...]   (C strings)
       raminit.py IMAGE BASE_HEX LIST_HEX x ADDR_HEX LEN_HEX          (hex dump)
       raminit.py IMAGE BASE_HEX LIST_HEX info                        (ranges)

  IMAGE     flat firmware image;  BASE_HEX  map address of its first byte
  LIST_HEX  map address of the first ROMINIT record (0xD5420 in 6G_1094:
            the loader at 0x230FC loads VA 0x4D5420)

Record types, as decoded from the loader at map address 0x230FC:
  0 end | 1 skip (3 bytes) | 3 <addr16><count16><len8><pattern>  repeat
  4 <addr32><count16><len8><pattern> repeat (len 0 = zero fill)
  5 <addr16><len16><data> | 6 <addr32><len16><data>
Read-only: nothing is written to disk.
"""
import struct
import sys

def unpack(data, off):
    ram = {}
    n = 0
    while True:
        t = data[off]
        if t == 0:
            break
        if t == 1:
            off += 3
        elif t in (3, 4):
            if t == 3:
                addr, cnt, ln = struct.unpack_from('<HHB', data, off + 1); hdr = 6
            else:
                addr, cnt, ln = struct.unpack_from('<IHB', data, off + 1); hdr = 8
            pat = data[off + hdr:off + hdr + ln] or b'\0'
            for _ in range(cnt):
                for c in pat:
                    ram[addr] = c; addr += 1
            off += hdr + ln
        elif t in (5, 6):
            if t == 5:
                addr, ln = struct.unpack_from('<HH', data, off + 1); hdr = 5
            else:
                addr, ln = struct.unpack_from('<IH', data, off + 1); hdr = 7
            for i in range(ln):
                ram[addr + i] = data[off + hdr + i]
            off += hdr + ln
        else:
            raise SystemExit('unknown record type %d at offset %X (after %d records)' % (t, off, n))
        n += 1
    return ram, n, off

def main():
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    data = open(sys.argv[1], 'rb').read()
    base, lst = int(sys.argv[2], 16), int(sys.argv[3], 16)
    ram, n, end = unpack(data, lst - base)
    cmd = sys.argv[4]
    if cmd == 'info':
        print('records %d, list ends at map %X, RAM %X..%X, %d bytes' % (n, end + base, min(ram), max(ram), len(ram)))
    elif cmd == 's':
        for a in sys.argv[5:]:
            addr = int(a, 16); s = bytearray()
            while addr in ram and ram[addr] and len(s) < 200:
                s.append(ram[addr]); addr += 1
            print('%06X  %r' % (int(a, 16), s.decode('latin-1')))
    elif cmd == 'x':
        addr, ln = int(sys.argv[5], 16), int(sys.argv[6], 16)
        for i in range(0, ln, 16):
            row = [ram.get(addr + i + j) for j in range(16)]
            print('%06X  %s' % (addr + i, ' '.join('--' if v is None else '%02x' % v for v in row)))
    else:
        sys.exit(__doc__)

if __name__ == '__main__':
    main()
