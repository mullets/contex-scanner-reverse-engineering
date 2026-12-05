import sys
b=open(sys.argv[1],'rb').read(); off=int(sys.argv[2],16); n=int(sys.argv[3],16); base=int(sys.argv[4],16) if len(sys.argv)>4 else 0
for i in range(0,n,16):
    c=b[off+i:off+i+16]
    print('%06X  %-48s %s'%(base+off+i,' '.join('%02x'%x for x in c),''.join(chr(x) if 32<=x<127 else '.' for x in c)))
