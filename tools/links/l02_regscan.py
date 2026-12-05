#!/usr/bin/env python3
"""l02_regscan.py <fw.bin> <code_end hex file-offset> <lo hex> <hi hex> [--detail]
Linear-sweep scan of the flat firmware for I/O accesses whose port (loaded in DX/EDX) lies in [lo,hi].
For each access it records: address (file-map = offset + 0x20000), direction, width, and the bit masks
applied around it (RMW set / clear masks, constant writes, masks tested after a read).
Output: one summary line per port, or (--detail) every access. Heuristic: results are leads, to be
confirmed by reading the disassembly (l02_adis.py)."""
import sys, collections, re
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
BASE = 0x20000
def main():
    b = open(sys.argv[1],'rb').read(); end = int(sys.argv[2],16)
    lo = int(sys.argv[3],16); hi = int(sys.argv[4],16); detail = '--detail' in sys.argv
    code = b[:end]; md = Cs(CS_ARCH_X86, CS_MODE_32)
    ins = []; pos = 0
    while pos < len(code):
        got = False
        for i in md.disasm(code[pos:pos+0x8000], BASE+pos):
            got = True; ins.append((i.address, i.mnemonic, i.op_str)); pos = i.address-BASE+i.size
        if not got: pos += 1
    acc = collections.defaultdict(list)
    dx = None
    A = ('al','ax','eax','ah')
    def imm(o):
        try: return int(o.split(', ')[1],0)
        except Exception: return None
    for n,(a,m,o) in enumerate(ins):
        if m == 'mov' and re.match(r'e?dx, 0x[0-9a-f]+$', o):
            dx = int(o.split(', ')[1],16); continue
        if m in ('call','ret'): dx = None
        if m not in ('in','out') or dx is None or not (lo <= dx <= hi) or 'dx' not in o: continue
        w = 16 if re.search(r'\bax\b', o) else (32 if 'eax' in o else 8)
        if m == 'in':
            ops = []; wr = False
            for (a2,m2,o2) in ins[n+1:n+14]:
                r = o2.split(',')[0].strip()
                if m2 == 'out' and 'dx' in o2: wr = True; break
                if m2 in ('call','ret','jmp','in'): break
                v = imm(o2)
                if r in A and v is not None and m2 in ('and','or','test','shr','sar','xor','cmp','bt'):
                    if r == 'ah' and m2 in ('and','or','test'): v <<= 8
                    ops.append('%s %X' % (m2, v & 0xFFFFFFFF))
            acc[dx].append((a, 'RMW' if wr else 'R', w, ops))
        else:
            prev = ins[max(0,n-14):n]
            if any(m2 == 'in' and 'dx' in o2 for (_,m2,o2) in prev): continue
            ops = []
            for (a2,m2,o2) in reversed(prev):
                if m2 == 'mov' and o2.split(',')[0].strip() in A:
                    v = imm(o2); ops.append('const %X' % v if v is not None else 'var'); break
                if m2 == 'xor' and o2 in ('al, al','ax, ax','eax, eax'): ops.append('const 0'); break
            acc[dx].append((a, 'W', w, ops))
    for p in sorted(acc):
        L = acc[p]
        if detail:
            for a,k,w,ops in L: print('%04X %06X %-3s %2d %s' % (p,a,k,w,'; '.join(ops)))
        else:
            c = collections.Counter(k for _,k,_,_ in L); masks = collections.Counter()
            for a,k,w,ops in L:
                for x in ops: masks[(k,x)] += 1
            top = ', '.join('%s:%s x%d' % (k,x,nn) for (k,x),nn in masks.most_common(14))
            print('%04X n=%d %s w=%s | %s' % (p,len(L),dict(c),sorted({w for _,_,w,_ in L}),top))
main()
