import collections,sys
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
b=open('/home/claude/fw/out/6G_1094.bin','rb').read(); base=0x20000
code=b[:0xD6A9A]
md=Cs(CS_ARCH_X86,CS_MODE_32); md.detail=False
dx=None; since=99
res=collections.defaultdict(lambda:{'r':[], 'w':[], 'sz':set()})
off=0
ins_list=[]
# linear sweep with resync
addr=base; pos=0
while pos<len(code):
    got=False
    for i in md.disasm(code[pos:pos+0x4000],base+pos):
        got=True
        m=i.mnemonic; o=i.op_str
        if m=='mov' and (o.startswith('dx, 0x') or o.startswith('edx, 0x')):
            try: dx=int(o.split(', ')[1],16); since=0
            except: pass
        elif m in('in','out'):
            sz='b'
            if 'ax' in o and 'eax' not in o: sz='w'
            if 'eax' in o: sz='d'
            if ', dx' in o or o.startswith('dx,'):
                if dx is not None and since<8:
                    d=res[dx]; (d['r'] if m=='in' else d['w']).append(i.address); d['sz'].add(sz)
            else:
                # imm port
                try:
                    p=int(o.split(',')[0] if m=='out' else o.split(',')[1],16)
                    d=res[p]; (d['r'] if m=='in' else d['w']).append(i.address); d['sz'].add(sz)
                except: pass
        elif m in('call','jmp','ret','retf') : pass
        since+=1
        pos=i.address-base+i.size
    if not got: pos+=1
import pickle
pickle.dump({k:dict(v) for k,v in res.items()},open('/home/claude/agents/fpga/io.pkl','wb'))
for p in sorted(res):
    if p>=0xF000 and p not in range(0xF400,0xF440): continue
    d=res[p]
    print('%04X r=%d w=%d sz=%s  W:%s R:%s'%(p,len(d['r']),len(d['w']),''.join(sorted(d['sz'])),' '.join('%X'%x for x in d['w'][:6]),' '.join('%X'%x for x in d['r'][:6])))
