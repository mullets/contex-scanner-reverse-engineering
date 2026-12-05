import sys; sys.path.insert(0,"/home/claude/agents/mapa/work")
import struct,sys
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
from callers import callers,b,base
import pickle,bisect
ram=pickle.load(open('/home/claude/fw/out/rammap.pkl','rb'));keys=sorted(ram)
def s(a):
    j=bisect.bisect_right(keys,a)-1
    if j>=0 and a<keys[j]+len(ram[keys[j]]): return ram[keys[j]][a-keys[j]:].split('\x00')[0]
md=Cs(CS_ARCH_X86,CS_MODE_32)
def window(a,before=0x50,after=0x50):
    # robust: disassemble from a-before trying offsets until instruction boundary hits a
    for bk in range(before,before+16):
        st=a-bk
        ins=list(md.disasm(b[st-base:a-base+after],st))
        if any(i.address==a for i in ins): return ins
    return []
for tgt,name in ((0x2AA88,'createTask'),(0x2A698,'createMbox')):
    print('==',name)
    for a in callers(tgt):
        ins=window(a)
        pre=[i for i in ins if i.address<a][-9:]
        post=[i for i in ins if i.address>a][:20]
        pushes=[i.op_str for i in pre if i.mnemonic=='push']
        err=None
        for i in post:
            if i.mnemonic=='call' and i.op_str=='0x21508':
                k=post.index(i); 
                if k>0 and post[k-1].mnemonic=='push': err=post[k-1].op_str
                break
        print('%X'%a,pushes,'err',err)
