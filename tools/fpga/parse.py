import sys,collections,hashlib
def parse(path):
    t=open(path,'rb').read().decode('latin-1')
    body=t.split('[DATA]',1)[1]
    mem={};base=0;rtypes=collections.Counter();bad=0;lens=collections.Counter();order=[];segs=[]
    for ln in body.split('\n'):
        ln=ln.strip()
        if not ln.startswith(':'): continue
        r=bytes.fromhex(ln[1:]); n=r[0]; a=(r[1]<<8)|r[2]; ty=r[3]; d=r[4:4+n]
        if sum(r)&0xff: bad+=1
        rtypes[ty]+=1
        if ty==0:
            lens[n]+=1
            for i,x in enumerate(d): mem[base+a+i]=x
        elif ty==4: base=((d[0]<<8)|d[1])<<16; order.append(('ELA',hex(base)))
        elif ty==2: base=((d[0]<<8)|d[1])<<4
        elif ty==1: break
    return mem,rtypes,bad,lens
if __name__=='__main__':
    for p in sys.argv[1:]:
        mem,rt,bad,lens=parse(p)
        ks=sorted(mem); lo,hi=ks[0],ks[-1]
        # contiguous segments
        segs=[];s=ks[0];pv=ks[0]
        for k in ks[1:]:
            if k!=pv+1: segs.append((s,pv)); s=k
            pv=k
        segs.append((s,pv))
        print(p.split('/')[-1],'rectypes',dict(rt),'badcsum',bad,'bytes',len(mem),'range %X-%X'%(lo,hi),'lens',dict(lens))
        print('  segs',[('%X'%a,'%X'%b,b-a+1) for a,b in segs][:8])
