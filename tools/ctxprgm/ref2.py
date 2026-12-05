import sys,struct
b=open('/home/claude/fw/out/6G_1094.bin','rb').read()
lim=0xA0000
for a in sys.argv[1:]:
    v=int(a,16);p=struct.pack('<I',v);out=[];i=-1
    while True:
        i=b.find(p,i+1,lim)
        if i<0:break
        out.append(hex(0x420000+i))
    print(hex(v),out)
