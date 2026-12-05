import sys
sys.path.insert(0,'/home/claude/agents/fpga')
from parse import parse
import os
X='/home/claude/fw/x_fw/'
for f in sorted(os.listdir(X)):
    if not f.endswith('.fpg'): continue
    mem,_,_,_=parse(X+f)
    lo=min(mem); hi=max(mem)
    img=bytearray(b'\xff'*(hi-lo+1))
    for k,v in mem.items(): img[k-lo]=v
    open('/home/claude/agents/fpga/bin/'+f[:-4]+'.img','wb').write(img)
    print(f,'base %X len %X'%(lo,len(img)),'FXTC at',[hex(lo+i) for i in range(len(img)-3) if img[i:i+4]==b'FXTC'][:5])
