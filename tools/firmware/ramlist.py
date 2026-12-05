import sys,struct,re
b=open(sys.argv[1],'rb').read(); lo=int(sys.argv[2],16); hi=int(sys.argv[3],16)
def rec_for(off):
    for p in range(off-7, max(off-70000,0), -1):
        if b[p]==6:
            addr,ln=struct.unpack_from('<IH',b,p+1)
            if addr<0x200000 and 0<ln and p+7<=off<p+7+ln: return p,addr,ln
    return None
for m in re.finditer(rb'[\n\r\t\x20-\x7e]{4,}',b[lo:hi]):
    o=lo+m.start(); r=rec_for(o)
    txt=m.group().decode('latin1').replace('\n','\\n').replace('\r','\\r')
    if r: print('%06X  %s'%(r[1]+(o-(r[0]+7)), txt[:110]))
