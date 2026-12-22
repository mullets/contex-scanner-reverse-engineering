from unicorn import *
from unicorn.x86_const import *
from pathlib import Path
import struct as S,hashlib
def image(name,digest,base=65536):
 b=Path(name).read_bytes()
 assert hashlib.sha256(b).hexdigest()==digest
 u=Uc(UC_ARCH_X86,UC_MODE_32)
 u.mem_map(0x70000,0x200000,3)
 u.mem_map(base,0x40000,3)
 u.mem_write(base,b[:0x2d000])
 u.mem_protect(base,0x23000,5)
 return u
def put(u,p,*args):u.mem_write(p,S.pack('<%dI'%len(args),*args))
def get(u,p):return int.from_bytes(u.mem_read(p,4),'little')
def run(u,a,b):
 u.emu_start(a,b,count=1000)
 assert u.reg_read(UC_X86_REG_EIP)==b,hex(u.reg_read(UC_X86_REG_EIP))
class Bus:
 def __init__(self):
  self.app=image('../ctx_scan_2000.dll','2ef750bf7c1fad031669d2b7ea539b981e8e95ea50a17b47f49e826306d43859',0x10000000)
  self.log=[]
 def read(self,n,t,q,data):
  u=self.app
  put(u,0x80000,0x70000,0,0x100000,n,t,q,0x90000)
  u.reg_write(UC_X86_REG_ESP,0x80000)
  run(u,0x1001ad80,0x1001ac30)
  sp=u.reg_read(UC_X86_REG_ESP)
  desc=get(u,sp+8)
  c=bytes(u.mem_read(desc+20,10))
  req=int.from_bytes(c[6:9],'big')
  assert c[0]==40 and c[2]==t and int.from_bytes(c[4:6],'big')==q and req==min(n,65536),(c.hex(),n,t,q)
  # Model completion with ILI and a residual count for a short transfer.
  missing=req-len(data)
  u.mem_write(0x100000,data)
  u.mem_write(get(u,sp+16),bytes([2 if missing else 1]))
  u.mem_write(0x1002d096,b'\x20'+missing.to_bytes(4,'big'))
  u.reg_write(UC_X86_REG_EAX,2 if missing else 0)
  u.reg_write(UC_X86_REG_ESP,sp+20)
  run(u,0x1001ac35,0x70000)
  assert u.reg_read(UC_X86_REG_EAX)==0 and get(u,0x90000)==len(data)
  self.log.append((n,c.hex(),missing,get(u,0x90000)))
  return bytes(u.mem_read(0x100000,get(u,0x90000)))
