import sys,re,struct
b=open(sys.argv[1],'rb').read()
offs=[m.start() for m in re.finditer(rb'Contex  ',b) if 0xaa000<=m.start()<0xad000]
print('ID  board f1 f2 prod  name              cam   tail')
for o in offs:
    s=o-0x12
    r=b[s:s+0x40]
    ID=r[0]; board=r[1:3].decode('latin-1'); f1,f2=r[4],r[5]
    prod=struct.unpack_from('<H',r,0x10)[0]
    name=r[0x1B:0x1B+16].decode('latin-1').rstrip()
    cam=r[0x2C:0x30].decode('latin-1')
    d1=struct.unpack_from('<I',r,0x0C)[0]
    print('%02X  SU%s  %d  %d  %04X  %-17s %s  %08X'%(ID,board,f1,f2,prod,name,cam,d1))
