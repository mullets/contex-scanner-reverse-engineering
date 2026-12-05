import sys
src,dst=sys.argv[1],sys.argv[2]
mem={}; base=0; start=None; n=0; bad=0; hdr=[]
indata=False
for line in open(src,'r',encoding='latin-1'):
    line=line.strip()
    if not indata:
        hdr.append(line)
        if line=='[DATA]': indata=True
        continue
    if not line.startswith(':'): 
        if line: hdr.append('??'+line[:60])
        continue
    b=bytes.fromhex(line[1:])
    if (sum(b)&0xFF)!=0: bad+=1
    ln=b[0]; addr=(b[1]<<8)|b[2]; typ=b[3]; d=b[4:4+ln]
    if typ==0:
        a=base+addr
        for i,x in enumerate(d): mem[a+i]=x
        n+=1
    elif typ==4: base=((d[0]<<8)|d[1])<<16
    elif typ==2: base=((d[0]<<8)|d[1])<<4
    elif typ==5: start=int.from_bytes(d,'big')
    elif typ==3: start=('CS:IP',d.hex())
    elif typ==1: pass
    else: hdr.append('rectype %d'%typ)
addrs=sorted(mem)
# ranges
rng=[]; s=addrs[0]; p=s
for a in addrs[1:]:
    if a!=p+1: rng.append((s,p)); s=a
    p=a
rng.append((s,p))
print('header:',hdr)
print('records',n,'bad checksums',bad,'bytes',len(addrs),'start',start)
big=[r for r in rng if r[1]-r[0]>=0]
print('ranges',len(rng))
# merge ranges with gaps < 4096 for display
m=[]; 
for r in rng:
    if m and r[0]-m[-1][1] < 0x1000: m[-1]=(m[-1][0],r[1])
    else: m.append(r)
for r in m: print(' %08X-%08X  (%d bytes)'%(r[0],r[1],r[1]-r[0]+1))
lo,hi=addrs[0],addrs[-1]
buf=bytearray(b'\xFF'*(hi-lo+1))
for a,x in mem.items(): buf[a-lo]=x
open(dst,'wb').write(buf)
print('wrote',dst,'base %08X size %d'%(lo,len(buf)))
