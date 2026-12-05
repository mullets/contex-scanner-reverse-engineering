import sys,struct
b=open(sys.argv[1],'rb').read(); base=0x20000
code=b[:0xD6A9A]
for t in sys.argv[2:]:
    v=struct.pack('<I',int(t,16)); res=[]; i=code.find(v)
    while i!=-1:
        res.append(base+i); i=code.find(v,i+1)
    print(t,' '.join('%X'%x for x in res))
