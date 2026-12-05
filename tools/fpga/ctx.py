import pickle,bisect,struct,sys,collections
io=pickle.load(open('/home/claude/agents/fpga/io.pkl','rb'))
ram=pickle.load(open('/home/claude/fw/out/rammap.pkl','rb'));keys=sorted(ram)
b=open('/home/claude/fw/out/6G_1094.bin','rb').read();base=0x20000
def s(a):
    j=bisect.bisect_right(keys,a)-1
    if j>=0 and a<keys[j]+len(ram[keys[j]]):
        t=ram[keys[j]][a-keys[j]:]
        return t.replace('\n','').replace('\r','')[:60]
def near(a,w=0x500):
    best=None
    lo=max(a-w-base,0)
    for i in range(lo,min(a+w-base,len(b)-5)):
        if b[i]==0x68:
            v=struct.unpack_from('<I',b,i+1)[0]
            if 0x8000<=v<0x21A64:
                t=s(v)
                if t and len(t)>6 and sum(c.isalpha() for c in t[:12])>5:
                    d=abs(base+i-a)
                    if best is None or d<best[0]: best=(d,t)
    return best
if __name__=='__main__':
    for p in [int(x,16) for x in sys.argv[1:]]:
        d=io[p]
        print('== %04X r%d w%d'%(p,len(d['r']),len(d['w'])))
        seen=set()
        accs=sorted(d['r']+d['w'])
        step=max(1,len(accs)//7)
        for a in accs[::step][:7]:
            n=near(a)
            print('   %X %s'%(a,('d=%d %r'%n) if n else ''))
