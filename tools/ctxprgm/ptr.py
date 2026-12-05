import sys,struct
b=open('/home/claude/fw/out/6G_1094.bin','rb').read()
def find(va):
    p=struct.pack('<I',va);out=[];i=-1
    while True:
        i=b.find(p,i+1)
        if i<0:break
        out.append(i)
    return out
for a in sys.argv[1:]:
    off=int(a,16); va=off+0x420000
    print(hex(off),'va',hex(va),[hex(x) for x in find(va)],'(file offs of refs; va %s)'%[hex(x+0x420000) for x in find(va)])
