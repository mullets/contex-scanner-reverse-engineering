"""Execute isolated original Delta_E routines with synthetic object. Not a scanner test."""
import pefile,sys,struct,csv
from pathlib import Path
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32
from unicorn.x86_const import *
r=Path(sys.argv[1]);out=Path(sys.argv[2]);p=pefile.PE(str(next(r.rglob('Delta_E.dll'))))
u=Uc(UC_ARCH_X86,UC_MODE_32);im=p.get_memory_mapped_image();base=p.OPTIONAL_HEADER.ImageBase
u.mem_map(base,(len(im)+4095)&~4095);u.mem_write(base,im);u.mem_map(0x20000000,0x10000);u.mem_map(0x30000000,0x1000)
obj=0x20001000;end=0x30000000;esp=0x20008000;args=[0x20005000+i*8 for i in range(3)]
context=u.context_save();pack=lambda x:struct.pack('<I',x)
def call(addr,argv,active):
 u.context_restore(context);u.mem_write(0x100230cc,pack(obj if active else 0));u.mem_write(esp,struct.pack('<'+'I'*(len(argv)+1),end,*argv));u.reg_write(UC_X86_REG_ESP,esp);u.reg_write(UC_X86_REG_EAX,0x99999999);u.emu_start(addr,end,count=1000);assert u.reg_read(UC_X86_REG_EIP)==end
rows=[]
for name,addr,zero,nonzero in [('Color',0x10003590,(12,14,-1),(10,12,-1)),('Neutral',0x10003570,(12,14,-1),(10,12,-1)),('Gray',0x10003550,(3.5,4,-1),(2,2.5,-1)),('FastGray',0x10003530,(4.5,5,-1),(3,3.5,-1))]:
 for flag in range(257):
  active=flag<256;u.mem_write(args[0],struct.pack('<3d',999,999,999));call(addr,args+[flag%256],active)
  actual=struct.unpack('<3d',u.mem_read(args[0],24));expected=(999,999,999) if not active else nonzero if flag else zero
  rows.append(dict(routine=name,input=flag if active else 'null object',expected=str(expected),actual=str(actual),pass_test=actual==expected))
for status in [*range(9),*range(10,256),None]:
 for flag in (0,1):
  if status is not None:u.mem_write(obj+0x18a0,pack(status))
  call(0x100034f0,[flag],status is not None);actual=u.reg_read(UC_X86_REG_EAX)&255
  rows.append(dict(routine='IsScannerApproved (negative branch only)',input=f'{status}:{flag}',expected='0',actual=actual,pass_test=actual==0))
with (out/'sm_native_limits.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print('SM tests',len(rows),'pass',sum(x['pass_test'] for x in rows))
