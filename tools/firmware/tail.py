import sys
sys.path.insert(0,'/home/claude/agents/mapa/work')
from hdl import *
def tail(p,n=14):
    j=hs.index(p); end=hs[j+1] if j+1<len(hs) else p+0x300
    ins=list(md.disasm(b[p-base:min(end,p+0x400)-base],p))
    k=None
    for idx,i in enumerate(ins[:40]):
        if i.mnemonic=='jne' and int(i.op_str,16)<i.address and i.address-int(i.op_str,16)<0x40:
            k=idx+1;break
    if k is None: k=0
    return ins[k:k+n]
if __name__=='__main__':
    want=sys.argv[1:]
    for i,nm,p in cmds:
        if nm in want:
            print('==',i,nm,hex(p))
            for x in tail(p): print('  %05X %s %s'%(x.address,x.mnemonic,x.op_str))
