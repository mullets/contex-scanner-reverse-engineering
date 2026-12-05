# map string file offsets <-> RAM addresses using load records: 06 <addr:4> <len:2> <data>
import sys,struct,re
b=open(sys.argv[1],'rb').read()
pats=[p.encode() for p in sys.argv[2:]]
def rec_for(off):
    # search backwards for record header containing off
    for p in range(off-7, max(off-70000,0), -1):
        if b[p]==6:
            addr,ln=struct.unpack_from('<IH',b,p+1)
            if addr<0x200000 and 0<ln and p+7<=off<p+7+ln:
                # sanity: preceded by 04 <addr> <len> 00 ?
                return p,addr,ln
    return None
for pat in pats:
    for m in re.finditer(re.escape(pat),b):
        o=m.start()
        # back up to string start
        s=o
        while s>0 and b[s-1]!=0: s-=1
        r=rec_for(o)
        e=b.find(b'\0',o)
        txt=b[s:e].decode('latin1').replace('\n','\\n').replace('\r','\\r')
        if r:
            p,addr,ln=r
            print('%06X ram=%06X  %s'%(o, addr+(s-(p+7)), txt[:90]))
        else:
            print('%06X ram=?       %s'%(o, txt[:90]))
