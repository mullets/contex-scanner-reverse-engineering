import sys,struct,re
d=open('/home/claude/fw/x_fw/CtxPrgm.exe','rb').read()
def refs(va):
    p=struct.pack('<I',va); out=[];i=-1
    while True:
        i=d.find(p,i+1,0x24000)
        if i<0:break
        out.append(0x400000+i)
    return out
for m in re.finditer(rb'[\x20-\x7e]{4,}',d[0x2a000:0x2b000]): pass
import sys
for a in sys.argv[1:]:
    va=int(a,16); print(hex(va),[hex(x) for x in refs(va)])
