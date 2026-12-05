#!/usr/bin/env python3
"""List every place where a given I/O port number is loaded into DX/EDX.

usage: io_scan.py IMAGE BASE_HEX PORT_HEX [PORT_HEX ...]
       io_scan.py IMAGE BASE_HEX LO_HEX-HI_HEX      (inclusive range)

Looks for `mov dx,imm16` (66 BA lo hi) and `mov edx,imm32` (BA lo hi 00 00)
and reports the kind of the next IN/OUT within 12 bytes. Raw byte scan, so a
hit can be a false positive inside data; confirm by disassembly.
"""
import sys

KIND = {0xEC: 'in8', 0xED: 'in16/32', 0xEE: 'out8', 0xEF: 'out16/32'}

def scan(data, base, ports):
    hits = {}
    n = len(data)
    for i in range(n - 6):
        port = None
        if data[i] == 0x66 and data[i + 1] == 0xBA:
            port = data[i + 2] | (data[i + 3] << 8); nxt = i + 4
        elif data[i] == 0xBA and data[i + 3] == 0 and data[i + 4] == 0 and (i == 0 or data[i - 1] != 0x66):
            port = data[i + 1] | (data[i + 2] << 8); nxt = i + 5
        if port is None or port not in ports:
            continue
        kind = 'ref'
        for j in range(nxt, min(nxt + 12, n)):
            if data[j] in KIND:
                kind = KIND[data[j]]
                break
        hits.setdefault(port, []).append((base + i, kind))
    return hits

def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    data = open(sys.argv[1], 'rb').read()
    base = int(sys.argv[2], 16)
    ports = set()
    for a in sys.argv[3:]:
        if '-' in a:
            lo, hi = (int(x, 16) for x in a.split('-'))
            ports.update(range(lo, hi + 1))
        else:
            ports.add(int(a, 16))
    hits = scan(data, base, ports)
    for p in sorted(ports):
        if p in hits:
            print('%04X n=%d  %s' % (p, len(hits[p]), ' '.join('%X:%s' % h for h in hits[p][:40])))
    if not hits:
        print('no hits')

if __name__ == '__main__':
    main()
