# flow.py <bin> <start hex> <len hex> : ordered prints/calls in a code range, strings resolved via load records
import sys,struct,re,bisect,pickle,os
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
b=open(sys.argv[1],'rb').read(); base=0x20000
cache='/home/claude/fw/out/rammap.pkl'
if os.path.exists(cache): ram=pickle.load(open(cache,'rb'))
else:
    recs=[]
    i=0xA0000; n=len(b)
    while i<n-8:
        if b[i]==6:
            addr,ln=struct.unpack_from('<IH',b,i+1)
            if addr<0x200000 and 0<ln<=0x8000 and i+7+ln<n and b[i+7+ln] in (4,6):
                recs.append((i+7,addr,ln)); i+=7+ln; continue
        i+=1
    ram={}
    for off,addr,ln in recs:
        d=b[off:off+ln]
        for m in re.finditer(rb'[\n\r\t\x20-\x7e]{3,}',d):
            ram[addr+m.start()]=m.group().decode('latin1')
    pickle.dump(ram,open(cache,'wb'))
keys=sorted(ram)
def s(a):
    if a in ram: return ram[a]
    j=bisect.bisect_right(keys,a)-1
    if j>=0 and a<keys[j]+len(ram[keys[j]]): return ram[keys[j]][a-keys[j]:]
    return None
start=int(sys.argv[2],16); ln=int(sys.argv[3],16)
md=Cs(CS_ARCH_X86,CS_MODE_32)
def firststr(t,depth=0):
    code=b[t-base:t-base+0x60]
    for i in md.disasm(code,t):
        if i.mnemonic=='push' and i.op_str.startswith('0x'):
            v=int(i.op_str,16); x=s(v)
            if x and len(x)>5: return x
        if i.mnemonic=='ret': break
    return None
pend=[]
for i in md.disasm(b[start-base:start-base+ln],start):
    if i.mnemonic=='push' and i.op_str.startswith('0x'):
        v=int(i.op_str,16); x=s(v)
        if x: pend.append(x)
    elif i.mnemonic=='call' and i.op_str.startswith('0x'):
        t=int(i.op_str,16)
        if t in (0x20f38,0x20d88):
            print('%06X PRINT %r'%(i.address, pend[-1] if pend else '?'))
        else:
            fs=firststr(t)
            print('%06X call %X%s'%(i.address,t,('   -> prints %r'%fs) if fs else ''))
        pend=[]
    elif i.mnemonic in('ret',):
        print('%06X ret'%i.address)
