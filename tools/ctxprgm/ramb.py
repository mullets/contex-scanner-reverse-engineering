import struct,sys
b=open('/home/claude/fw/out/6G_1094.bin','rb').read()
i=0xA0000;n=len(b);recs=[]
while i<n-8:
    if b[i]==6:
        addr,ln=struct.unpack_from('<IH',b,i+1)
        if addr<0x200000 and 0<ln<=0x8000 and i+7+ln<n and b[i+7+ln] in (4,6):
            recs.append((i+7,addr,ln)); i+=7+ln; continue
    i+=1
def read(a,l):
    for off,ad,ln in recs:
        if ad<=a<ad+ln: return b[off+a-ad:off+a-ad+l]
    return None
if __name__=='__main__':
    a=int(sys.argv[1],16); l=int(sys.argv[2],16)
    d=read(a,l)
    for k in range(0,l,16): print('%X'%(a+k),d[k:k+16].hex(' '))
