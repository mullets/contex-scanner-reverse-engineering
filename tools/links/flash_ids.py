#!/usr/bin/env python3
"""Enumerate the flash IDs accepted by the flash-identify routine of the
Contex 6G firmware (routine at map address 0x401A8 in 6G_1094) and, for each,
the name it prints and the geometry variables it stores.

usage: flash_ids.py IMAGE BASE_HEX ROMINIT_LIST_HEX [ROUTINE_HEX]

Method: the routine builds ID = (manufacturer << 16) | device, then goes
through compare/jump-table code.  This script brute-forces every ID with a
manufacturer byte 0x01..0x20 and a 16-bit device code through a small
interpreter of exactly the instructions that the routine uses (cmp/ja/je/jne,
add/sub/dec, table jumps, push/call, mov to the three geometry variables)
and reports the IDs that do not end in the "unknown device" error call.
Read-only.
"""
import struct
import sys
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
from capstone.x86 import X86_OP_IMM, X86_OP_MEM, X86_OP_REG

sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from raminit import unpack  # noqa: E402

VA = 0x400000

def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    data = open(sys.argv[1], 'rb').read()
    base = int(sys.argv[2], 16)
    ram, _, _ = unpack(data, int(sys.argv[3], 16) - base)
    start = int(sys.argv[4], 16) if len(sys.argv) > 4 else 0x401A8
    md = Cs(CS_ARCH_X86, CS_MODE_32); md.detail = True
    cache = {}

    def ins_at(a):
        if a not in cache:
            cache[a] = next(md.disasm(data[a - base:a - base + 16], a))
        return cache[a]

    def rd8(va):  return data[va - VA - base]
    def rd32(va): return struct.unpack_from('<I', data, va - VA - base)[0]
    def cstr(a):
        s = bytearray()
        while a in ram and ram[a]:
            s.append(ram[a]); a += 1
        return s.decode('latin-1').strip()

    # entry of the decision code = first "shr eax,0x10" after start
    a = start
    while True:
        i = ins_at(a)
        if i.mnemonic == 'shr' and i.op_str == 'eax, 0x10':
            entry = a; break
        a += i.size

    # variable that holds the ID = first absolute store after the indirect call
    idvar = None; a = start
    while idvar is None:
        i = ins_at(a)
        if i.mnemonic == 'mov' and i.op_str.startswith('dword ptr [0x') and i.op_str.endswith('], eax'):
            idvar = i.operands[0].mem.disp & 0xFFFFFFFF
        a += i.size

    def run(idv):
        reg = {'eax': idv, 'ecx': 0, 'edx': 0, 'esi': 0, 'esp': 0}
        mem = {idvar: idv}; names = []; err = False; pending = []
        zf = cf = False
        a = entry
        for _ in range(400):
            i = ins_at(a); nxt = a + i.size; m = i.mnemonic; ops = i.operands
            def val(o):
                if o.type == X86_OP_IMM: return o.imm & 0xFFFFFFFF
                if o.type == X86_OP_REG: return reg.get(i.reg_name(o.reg), 0)
                if o.type == X86_OP_MEM:
                    if o.mem.base or o.mem.index: return None
                    return mem.get(o.mem.disp & 0xFFFFFFFF, ram_dw(o.mem.disp & 0xFFFFFFFF))
            def ram_dw(ad):
                return sum(ram.get(ad + k, 0) << (8 * k) for k in range(4))
            if m == 'shr':
                reg['eax'] >>= ops[1].imm
            elif m == 'dec':
                r = i.reg_name(ops[0].reg); reg[r] = (reg[r] - 1) & 0xFFFFFFFF; zf = reg[r] == 0
            elif m in ('cmp', 'sub', 'add'):
                x = val(ops[0]); y = val(ops[1])
                if m == 'add':
                    r = (x + y) & 0xFFFFFFFF
                else:
                    r = (x - y) & 0xFFFFFFFF; cf = x < y
                zf = r == 0
                if m != 'cmp' and ops[0].type == X86_OP_REG:
                    reg[i.reg_name(ops[0].reg)] = r
            elif m in ('ja', 'je', 'jne'):
                take = {'ja': (not cf and not zf), 'je': zf, 'jne': not zf}[m]
                if take: nxt = ops[0].imm
            elif m == 'jmp':
                if ops[0].type == X86_OP_IMM:
                    nxt = ops[0].imm
                else:  # jmp [reg*4 + table]
                    idx = reg[i.reg_name(ops[0].mem.index)]
                    nxt = rd32((ops[0].mem.disp & 0xFFFFFFFF) + 4 * idx) - VA
            elif m == 'xor':
                reg[i.reg_name(ops[0].reg)] = 0
            elif m == 'mov':
                d, s = ops
                if d.type == X86_OP_REG and s.type == X86_OP_MEM and s.mem.base:
                    # mov cl/dl, [eax + table]
                    reg[{'cl': 'ecx', 'dl': 'edx'}[i.reg_name(d.reg)]] = rd8((s.mem.disp & 0xFFFFFFFF) + reg[i.reg_name(s.mem.base)])
                elif d.type == X86_OP_REG:
                    reg[i.reg_name(d.reg)] = val(s)
                elif d.type == X86_OP_MEM and not d.mem.base:
                    mem[d.mem.disp & 0xFFFFFFFF] = val(s)
            elif m == 'push':
                if not (ops[0].type == X86_OP_REG and i.reg_name(ops[0].reg) == 'esi'):  # callee-save, not an argument
                    pending.append(val(ops[0]))
            elif m == 'pop':
                pass
            elif m == 'call':
                tgt = ops[0].imm if ops[0].type == X86_OP_IMM else None
                if pending and pending[-1] is not None and 0x8000 <= pending[-1] < 0x80000 and len(pending) == 1:
                    names.append(cstr(pending[-1]))
                elif len(pending) > 1:
                    err = True       # multi-argument call = error raise
                pending = []
            elif m == 'ret':
                break
            a = nxt
            if a == ret_guard:
                break
        return names, mem, err

    # stop when the code reaches "add eax, 0x400000" (geometry already stored)
    a = entry; ret_guard = None
    while ret_guard is None:
        i = ins_at(a)
        if i.mnemonic == 'add' and i.op_str == 'eax, 0x400000':
            ret_guard = a
        a += i.size

    print('decision code at %X, geometry stored before %X' % (entry, ret_guard))
    print('%-8s %-4s %-6s %-22s %s' % ('ID', 'mfr', 'dev', 'name printed', 'variables stored'))
    # manufacturers that pass the first switch (cheap pre-filter)
    good = [m for m in range(1, 0x21) if not run((m << 16) | 0xFFFF)[2] or run((m << 16) | 0xFFFF)[0]]
    for mfr in good:
        for dev in range(0x10000):
            idv = (mfr << 16) | dev
            names, mem, err = run(idv)
            if err or len(names) < 2:
                continue
            print('%06X   %02X   %04X   %-22s %s' % (idv, mfr, dev, ' '.join(names),
                  ' '.join('[%X]=%X' % kv for kv in sorted(mem.items()) if kv[0] != idvar)))

if __name__ == '__main__':
    main()
