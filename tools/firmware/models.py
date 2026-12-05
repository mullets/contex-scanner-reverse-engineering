import sys,re
b=open(sys.argv[1],'rb').read(); base=0x20000
# find all "Contex  " occurrences in the model table area
offs=[m.start() for m in re.finditer(rb'Contex  ',b) if 0xaa000<=m.start()<0xad000]
print('entries',len(offs),'first %X last %X'%(base+offs[0],base+offs[-1]),'step',set(offs[i+1]-offs[i] for i in range(len(offs)-1)))
step=0x40
first=offs[0]
for k,o in enumerate(offs):
    rec=b[o-10:o-10+step]
    name=rec[10:].split(b'\0')[0]
    txt=rec[10:10+40].decode('latin-1').replace('\0','.')
    print('%2d %05X  pre=%s  %s'%(k,base+o,rec[:10].hex(),txt))
