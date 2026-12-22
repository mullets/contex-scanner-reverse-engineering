from unicorn import *
from unicorn.x86_const import *
import struct as s,hashlib
from pathlib import Path
b=Path('drv/scsiscan.sys').read_bytes()
assert hashlib.sha256(b).hexdigest()=='e475a8ea9f014bb195dd36cc64edb28070f03219ac5e82aaa48af620f5ad1958'
u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(0,0x400000,3);u.mem_write(0x10000,b);u.mem_protect(0x10000,0x1000,5)
for n in [8,21360,31950,32040,32130,63990,64080,64170,65536]:
 u.mem_write(0x80000,s.pack('<III',0x10859,0x90000,n))
 u.mem_write(0x90000,b'\x28'+bytes(9))
 u.reg_write(UC_X86_REG_ESP,0x80000)
 u.emu_start(0x1083c,0x10859,count=20)
 c=u.mem_read(0x90000,10)
 assert int.from_bytes(c[6:9],'big')==n
 print('scsiscan',n,c.hex())
from fw import b
u.mem_map(0x420000,0x200000,3);u.mem_write(0x420000,bytes(b));u.mem_protect(0x420000,0x200000,5)
w=lambda p,x:u.mem_write(p,s.pack('<I',x))
g=lambda p:s.unpack('<I',u.mem_read(p,4))[0]
w(0x49398,2)
for p in [0xa9bdc,0xa9ffc]:
 u.mem_write(0x48a28,bytes(b[p-32:p+24]))
 for i in [0,1]:
  w(0x80008,i);w(0x80000-0x74,0x90000);u.mem_write(0x90000,s.pack("<8H",0,0,9700,0,1100,0,0,0))
  for r,v in [(UC_X86_REG_EBP,0x80000),(UC_X86_REG_EBX,i),(UC_X86_REG_EAX,g(0x48a28))]:u.reg_write(r,v)
  if g(0x48a28)==5:continue
  u.emu_start(0x495be6,0x495edd if i else 0x495ee4,count=75)
  pc=u.reg_read(UC_X86_REG_EIP)
  print(hex(p),i,g(0x48a28),hex(pc),[g(0x80000-x)&65535 for x in [0x44,0x48,0x58,0x24]] if pc in (0x495edd,0x495ee4) else 'outro ramo')
  if p==0xa9ffc and i==1:assert g(0x80000-0x44)==1060
