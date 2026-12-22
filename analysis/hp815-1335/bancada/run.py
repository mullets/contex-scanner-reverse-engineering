import sys,struct as st
sys.path.insert(0,'/tmp/emu')
from unicorn import *
from unicorn.x86_const import *
u=Uc(UC_ARCH_X86,UC_MODE_32)
for base,name in [(0x11050000,'Cam_Ajst'),(0x10000000,'CamAdjWz')]:
 u.mem_map(base,0x200000);u.mem_write(base,open(name+'.dll','rb').read())
u.mem_map(0x100000,0x800000)
o=0x200000
def w(p,v,t='I'):u.mem_write(p,st.pack('<'+t,v))
def get(p,t='I'):return st.unpack('<'+t,u.mem_read(p,st.calcsize('<'+t)))[0]
def call(p,*args,end=0x800000,ecx=o):
 for i,v in enumerate([end,*args]):w(0x700000+i*4,v)
 for k,v in [(UC_X86_REG_ESP,0x700000),(UC_X86_REG_ECX,ecx),(UC_X86_REG_FPCW,895)]:u.reg_write(k,v)
 try:u.emu_start(p,end,count=10000000)
 except:print(hex(u.reg_read(UC_X86_REG_EIP)));raise
 assert u.reg_read(UC_X86_REG_EIP)==end,hex(u.reg_read(UC_X86_REG_EIP))
 return u.reg_read(UC_X86_REG_EAX)
u.mem_protect(0x11051000,0x23000,5);u.mem_protect(0x10001000,0x2e000,5)
u.mem_write(0x810000,b'\xc3')
w(0x110743d4,0x810000)
def logonly(u,a,n,d):
 sp=u.reg_read(UC_X86_REG_ESP)
 u.reg_write(UC_X86_REG_ESP,sp+4);u.reg_write(UC_X86_REG_EIP,get(sp))
for pc in (0x1105f2b0,0x10022610):u.hook_add(UC_HOOK_CODE,logonly,begin=pc,end=pc)
