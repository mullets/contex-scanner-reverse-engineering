from fw import b,st
import sys
sys.path.insert(0,'/tmp/emu')
from unicorn import *
from unicorn.x86_const import *
u=Uc(UC_ARCH_X86,UC_MODE_32)
u.mem_map(0,0x400000,3);u.mem_map(0x420000,0x200000,3);u.mem_write(0x420000,bytes(b));u.mem_protect(0x420000,0x200000,5)
u.mem_write(0x49398,st.pack('I',2))
for offset in [0xa9bdc,0xa9ffc]:
 u.mem_write(0x48a44,bytes(b[offset-4:offset+24]))
 for pc,end in [(0x4a9914,0x4a9959),(0x4a9ceb,0x4a9d30),(0x4aa093,0x4aa0d7)]:
  for i in range(2):
   for reg,val in [(UC_X86_REG_ESI,i),(UC_X86_REG_EDI,i),(UC_X86_REG_EBX,i),(UC_X86_REG_ESP,0x100000)]:u.reg_write(reg,val)
   u.emu_start(pc,end,count=100)
   assert u.reg_read(UC_X86_REG_EIP)==end
   msg,l,r,cam=st.unpack('4I',u.mem_read(u.reg_read(UC_X86_REG_ESP),16))
   print(hex(offset),hex(pc),chr(cam),l,r,10680-l-r)
   assert msg==0x1dcc8 and l==[676,966][i] and r==[966,676][i]
assert u.mem_read(0x420000,len(b))==b
