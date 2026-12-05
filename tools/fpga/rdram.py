import struct
b=open('/home/claude/fw/out/6G_1094.bin','rb').read()
recs=[]
i=0x20000-0x20000;n=len(b)
while i<n-8:
    if b[i]==6:
        addr,ln=struct.unpack_from('<IH',b,i+1)
        if addr<0x200000 and 0<ln<=0x8000 and i+7+ln<n and b[i+7+ln] in (4,6):
            recs.append((i+7,addr,ln)); i+=7+ln; continue
    i+=1
def rd(a,n=4):
    for off,ad,ln in recs:
        if ad<=a and a+n<=ad+ln: return b[off+a-ad:off+a-ad+n]
    return None
if __name__=='__main__':
    import sys
    print(len(recs),'recs')
    for a in sys.argv[1:]:
        v=rd(int(a,16)); print(a,v.hex() if v else None, struct.unpack('<I',v)[0] if v else '')
