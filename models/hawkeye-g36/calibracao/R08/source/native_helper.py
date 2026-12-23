import struct, re, numpy as np, pefile
from unicorn import *
from unicorn.x86_const import *
class Native:
 def __init__(self,dll,ver):
  p=pefile.PE(str(dll)); self.im=p.get_memory_mapped_image();self.u=u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(0x10000000,(len(self.im)+4095)&~4095);u.mem_write(0x10000000,self.im)
  u.mem_map(0x20000000,0x200000);u.mem_map(0x30000000,0x1000)
  self.obj=0x20001000;self.data=0x20010000;self.out=0x20002000;self.esp=0x201f0000;self.end=0x30000000;self.center=0x10021320+(0x90 if ver=='793' else 0);self.split_start=0x10015d05-(0x10 if ver=='793' else 0);self.split_end=0x10015d45-(0x10 if ver=='793' else 0)
  self.stub=0x30000100;u.mem_write(0x1003f3dc,struct.pack('<I',self.stub));u.hook_add(UC_HOOK_CODE,self.find,begin=self.stub,end=self.stub)
  self.ctx=u.context_save()
 def find(self,u,addr,size,user):
  sp=u.reg_read(UC_X86_REG_ESP);ret,addr,start=struct.unpack('<3I',u.mem_read(sp,12));needle=bytes(u.mem_read(addr,64)).split(b'\0')[0]
  u.reg_write(UC_X86_REG_EAX,self.txt.find(needle,start)&0xffffffff);u.reg_write(UC_X86_REG_ESP,sp+12);u.reg_write(UC_X86_REG_EIP,ret)
 def header(self,raw):
  u=self.u;u.context_restore(self.ctx);self.txt=raw[:100].split(b'\0')[0];u.mem_write(self.esp,struct.pack('<I',self.end));u.reg_write(UC_X86_REG_ESP,self.esp);u.reg_write(UC_X86_REG_ECX,self.obj);u.emu_start(0x10006120,self.end,count=500)
  return u.reg_read(UC_X86_REG_EAX)&255
 def rgb(self,raw):
  if len(raw)%3:raise ValueError('only valid triples for this test')
  u=self.u;u.context_restore(self.ctx);a=[0x20080000,0x200c0000,0x20100000];n=len(raw)//3
  u.mem_write(self.data,raw);u.mem_write(self.obj+0x31c,struct.pack('<3I',*a));u.reg_write(UC_X86_REG_EBP,self.data);u.reg_write(UC_X86_REG_ESI,self.obj);u.reg_write(UC_X86_REG_EDI,len(raw));u.reg_write(UC_X86_REG_ESP,self.esp)
  u.emu_start(self.split_start,self.split_end,count=20*len(raw)+100);assert u.reg_read(UC_X86_REG_EIP)==self.split_end
  return all(bytes(u.mem_read(addr,n))==raw[i::3] for i,addr in enumerate(a))
 def line(self,a,start,stop,channel=0):
  a=np.ascontiguousarray(a,np.uint8); n=len(a);channels=1 if a.ndim==1 else a.shape[1];u=self.u;u.context_restore(self.ctx)
  u.mem_write(self.obj,b'\0'*0x100);u.mem_write(self.data,a.tobytes());u.mem_write(self.obj+0x10,struct.pack('<I',self.data));u.mem_write(self.obj+0x38,struct.pack('<I',n));u.mem_write(self.obj+0x4c,struct.pack('<I',1 if channels==1 else 2));u.mem_write(self.out,b'\0'*8)
  u.mem_write(self.esp,struct.pack('<9I',self.end,0,start,stop,128,self.out,channel,0,0));u.reg_write(UC_X86_REG_ESP,self.esp);u.reg_write(UC_X86_REG_ECX,self.obj)
  u.emu_start(self.center,self.end,count=300*n+1000);assert u.reg_read(UC_X86_REG_EIP)==self.end
  return u.reg_read(UC_X86_REG_EAX)&255,struct.unpack('<d',u.mem_read(self.out,8))[0],struct.unpack('<d',u.mem_read(self.obj,8))[0]
