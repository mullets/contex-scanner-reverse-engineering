import struct,pickle,bisect,sys
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
b=open('/home/claude/fw/out/6G_1094.bin','rb').read(); base=0x20000
ram=pickle.load(open('/home/claude/fw/out/rammap.pkl','rb'))
keys=sorted(ram)
def s(a):
    if a in ram: return ram[a]
    j=bisect.bisect_right(keys,a)-1
    if j>=0 and a<keys[j]+len(ram[keys[j]]): return ram[keys[j]][a-keys[j]:]
    return None
o0=0xac8e4
cmds=[]
for i in range(164):
    o=o0+i*36
    nm=b[o:o+32].split(b'\0')[0].decode()
    p=struct.unpack_from('<I',b,o+32)[0]-0x400000
    cmds.append((i,nm,p))
hs=sorted(set(p for _,_,p in cmds))
md=Cs(CS_ARCH_X86,CS_MODE_32); md.detail=False
def analyze(p,maxlen=0x600):
    j=hs.index(p); end=hs[j+1] if j+1<len(hs) else p+0x300
    end=min(end,p+maxlen)
    strs=[];calls=[];ports=[];ramrefs=[]
    for ins in md.disasm(b[p-base:end-base],p):
        if ins.mnemonic in('push','mov') and '0x' in ins.op_str and not ins.op_str.startswith(('dx','ax','al')):
            for tok in ins.op_str.replace(',',' ').split():
                if tok.startswith('0x'):
                    try: v=int(tok,16)
                    except: continue
                    if 0x1000<=v<0x200000:
                        x=s(v)
                        if x and len(x)>=3 and x not in strs and not x.startswith('\x00'): strs.append(x)
        if ins.mnemonic=='call' and ins.op_str.startswith('0x'):
            calls.append(int(ins.op_str,16))
        if ins.mnemonic=='mov' and ins.op_str.startswith('dx, 0x'):
            ports.append(int(ins.op_str.split(',')[1],16))
    return end,strs,calls,ports
if __name__=='__main__':
    for i,nm,p in cmds:
        end,strs,calls,ports=analyze(p)
        print('#%d %s H=%X len=%X'%(i,nm,p,end-p))
        for x in strs[:8]: print('    S:',repr(x)[:110])
        print('    C:',' '.join('%X'%c for c in calls[:20]),' P:',' '.join('%X'%x for x in sorted(set(ports))))
