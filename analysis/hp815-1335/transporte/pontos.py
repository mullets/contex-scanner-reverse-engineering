from unicorn import *
from unicorn.x86_const import *
import struct,csv,itertools
u=Uc(UC_ARCH_X86,UC_MODE_32)
u.mem_map(0,0x420000,3);u.mem_map(0x420000,0x200000,5)
u.mem_write(0x420000,open('1335.bin','rb').read())
def stop(u,a,n,data):u.emu_stop()
w=csv.writer(open('pontos.csv','w'));w.writerow(['ponto','c1','c2','c3','ramo','pc'])
for pc,bad,lab in [(0x43cfb8,0,'W'),(0x43d078,255,'B')]:
 for a in [pc+42,pc+136]:u.hook_add(UC_HOOK_CODE,stop,begin=a,end=a)
 cases=set(itertools.product([0,1,21,95,254,255],repeat=3))
 for j in range(3):
  for k in range(256):
   a=[100]*3;a[j]=k;cases.add(tuple(a))
 for t in sorted(cases):
  u.mem_write(0x100000,struct.pack('<II',0x200000,0x120000));u.mem_write(0x120000,bytes(t));u.reg_write(UC_X86_REG_ESP,0x100000)
  u.emu_start(pc,0x200000,count=100)
  end=u.reg_read(UC_X86_REG_EIP);assert end==pc+(136 if bad in t else 42)
  w.writerow([lab,*t,'invalido' if bad in t else 'valido',hex(end)])
