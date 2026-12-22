import hashlib,struct
from pathlib import Path
from unicorn import *
from unicorn.x86_const import *
class Driver:
 def __init__(self):
  b=Path('orig/scsiscan.sys').read_bytes()
  assert hashlib.sha256(b).hexdigest()=='e475a8ea9f014bb195dd36cc64edb28070f03219ac5e82aaa48af620f5ad1958'
  u=self.u=Uc(UC_ARCH_X86,UC_MODE_32)
  u.mem_map(0x10000,0x3000,5);u.mem_write(0x10000,b)
  u.mem_map(0x20000,0x20000,3)
 def build(self,desc,pages=17,off=0,maximum=65536):
  u=self.u
  def w(p,v):u.mem_write(p,struct.pack('<I',v))
  def g(p):return struct.unpack('<I',u.mem_read(p,4))[0]
  def run(a,b):
   u.emu_start(a,b,count=500)
   assert u.reg_read(UC_X86_REG_EIP)==b,hex(u.reg_read(UC_X86_REG_EIP))
  u.mem_write(0x24000,desc)
  w(0x28000-0x24,0x24000);w(0x21008,44);w(0x2200c,0x24000);w(0x22004,0x25000)
  w(0x25014,g(0x24010));w(0x25010,0x100000);w(0x25018,off)
  w(0x28000-0x28,0x26000);w(0x26030,0x27000)
  w(0x27008,maximum);w(0x2700c,pages)
  for reg,x in [(UC_X86_REG_ESP,0x30000),(UC_X86_REG_EBP,0x28000),(UC_X86_REG_EDI,0x21000),(UC_X86_REG_ESI,0x22000)]:u.reg_write(reg,x)
  run(0x116d1,0x11aff)
  assert g(u.reg_read(UC_X86_REG_ESP)+4)==104
  u.reg_write(UC_X86_REG_EAX,0x29000)
  u.reg_write(UC_X86_REG_ESP,u.reg_read(UC_X86_REG_ESP)+12)
  run(0x11b05,0x1170c)
  return bytes(u.mem_read(0x24014,desc[12])),g(0x2904c)
class Bridge:
 def __init__(self):
  self.ctx,self.sbp=Uc(UC_ARCH_X86,UC_MODE_32),Uc(UC_ARCH_X86,UC_MODE_32)
  for u,name,addr,h in [(self.ctx,'CtxScsi.dll',0x10000000,'96932d996f699171834911447756e783c4563d75b90d183b063d86b649955e7c'),(self.sbp,'sbp2port.sys',0x10000,'23eb29817a56adaf29461af9f707f22de25cf138cc0fd0f53bcd39b43ff3a85d')]:
   b=Path('orig',name).read_bytes();assert hashlib.sha256(b).hexdigest()==h
   u.mem_map(addr,0x20000,5);u.mem_write(addr,b);u.mem_map(0x40000,0x30000,3)
 def ioctl(self,desc):
  u=self.ctx;u.mem_write(0x41000,desc);u.mem_write(0x50020,struct.pack('<I',0x41000))
  u.reg_write(UC_X86_REG_ESP,0x50000);u.reg_write(UC_X86_REG_ESI,0x40000)
  u.emu_start(0x100031b8,0x100031e8,count=40)
  a=struct.unpack('<8I',u.mem_read(u.reg_read(UC_X86_REG_ESP),32))
  assert a[1:4]==(0x190012,0x41000,44) and a[5]==int.from_bytes(desc[16:20],'little')
  return bytes(u.mem_read(a[2],a[3]))
 def orb(self,c):
  u=self.sbp;u.mem_write(0x41014,struct.pack('<III',0x42000,0,0x43000))
  u.mem_write(0x4200a,bytes([len(c)]));u.mem_write(0x42030,c)
  u.reg_write(UC_X86_REG_EDX,0x41000);u.reg_write(UC_X86_REG_ESP,0x50000)
  u.emu_start(0x15911,0x15946,count=60)
  out=bytes(u.mem_read(0x43014,12));assert out==c.ljust(12,b'\0')
  return out
