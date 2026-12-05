import sys; sys.path.insert(0,"/home/claude/agents/mapa/work")
import pickle,collections,json
from callers import callers,b,base
hits=pickle.load(open('prefix_hits.pkl','rb'))
allh=sorted((a,k) for k,v in hits.items() for a in v)
import bisect
addrs=[a for a,_ in allh]
def fstart(a):
    for x in range(a,max(a-0x1800,base),-1):
        o=x-base
        if b[o-1] in (0x90,0xCC) and b[o] not in (0x90,0xCC) and (x%4==0 or x%8==0): 
            # require prior padding of >=1
            return x
    return None
def mod(a,w=0x500):
    lo=bisect.bisect_left(addrs,a-w); hi=bisect.bisect_right(addrs,a+w)
    c=collections.Counter(allh[i][1] for i in range(lo,hi))
    return c.most_common(2)
def pushimm(a):
    # find preceding push imm within 3 instrs before call: check bytes a-2 (6a xx) or a-5 (68 imm32)
    o=a-base
    if b[o-2]==0x6a: return b[o-1]
    if b[o-5]==0x68: return int.from_bytes(b[o-4:o],'little')
    return None
if __name__=='__main__':
    out=[]
    for a in callers(0x21508):
        v=pushimm(a)
        out.append((a,v,fstart(a),mod(a)))
    for a,v,f,m in out: print('%X idx=%s func=%s mod=%s'%(a,v,hex(f) if f else None,m))
    json.dump([(a,v,f,m) for a,v,f,m in out],open('raisers.json','w'))
