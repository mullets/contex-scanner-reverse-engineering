from xp import Driver,Bridge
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
  self.app=image('orig/ctx_scan_2000.dll','2ef750bf7c1fad031669d2b7ea539b981e8e95ea50a17b47f49e826306d43859',0x10000000)
  self.log=[]
  put(self.app,0x1002d090,0x91000)
  put(self.app,0x91000,0x92000)
  self.events=[]
  from firmware import FW
  self.fw=FW();self.bounds=[];self.ff=[];self.rows=[]
  self.bridge=Bridge();self.driver=Driver();self.wire=[]
 def forward(self,u,desc,c):
  b=self.bridge.ioctl(bytes(u.mem_read(desc,52)))
  if len(c)==10:
   out,size=self.driver.build(b)
   assert out[:6]==c[:6] and out[9:]==c[9:] and size==get(u,desc+16)
  else:out,size=c,get(u,desc+16)
  self.wire.append([c.hex(),out.hex(),size,self.bridge.orb(out).hex()])
 def request(self,n,t,q,data,send=False):
  u=self.app
  put(u,0x80000,0x70000,0,0x100000,n,t,q,0x90000)
  u.reg_write(UC_X86_REG_ESP,0x80000)
  if send:u.mem_write(0x100000,data)
  run(u,0x1001b000 if send else 0x1001ad80,0x1001c70e)
  sp=u.reg_read(UC_X86_REG_ESP)
  desc=get(u,sp+4)
  c=bytes(u.mem_read(desc+20,10))
  self.forward(u,desc,c)
  cdb=bytes.fromhex(self.wire[-1][-1])[:10]
  if send and (t,q)==(131,4):self.bounds.append(self.fw.send(t,q,data,cdb))
  if not send and (t,q)==(255,2):
   sizes=self.fw.sizes(cdb)
   assert data==b""
   data=sizes;self.ff.append([self.mode,data.hex()])
  req=int.from_bytes(c[6:9],'big')
  assert (c[0],c[2],int.from_bytes(c[4:6],'big'),req)==(42 if send else 40,t,q,min(n,65536))
  assert get(u,desc+8)==(128 if send else 64) and get(u,desc+16)==(1 if send and n==0 else req),(c.hex(),n,get(u,desc+8),get(u,desc+16))
  buf=get(u,desc+44);status=get(u,desc+36);sense=get(u,desc+40)
  assert buf==0x100000 and status==u.reg_read(UC_X86_REG_EBP) and sense==0x1002d094
  missing=req-len(data)
  assert missing>=0
  if send:assert bytes(u.mem_read(buf,req))==data
  else:u.mem_write(buf,data)
  u.mem_write(status,bytes([2 if missing else 1]))
  u.mem_write(sense,(b'\xf0\x00\x20'+missing.to_bytes(4,'big')+bytes(7)) if missing else bytes(14))
  u.reg_write(UC_X86_REG_EAX,0)
  u.reg_write(UC_X86_REG_ESP,sp+16)
  run(u,0x1001c711,0x70000)
  rc=u.reg_read(UC_X86_REG_EAX)
  self.events.append([c.hex(),n,req,missing,rc,data.hex() if len(data)<=8 else hashlib.sha256(data).hexdigest()])
  assert rc==0,(rc,get(u,0x90000))
  if not send:
   assert get(u,0x90000)==len(data)
   self.log.append((n,c.hex(),missing,get(u,0x90000)))
   return bytes(u.mem_read(buf,len(data)))
 read=request
 def control(self,slot,args,data):
  start,op={0x2f350:(0x1001a7e0,36),0x2f358:(0x1001a140,0),0x2f370:(0x1001a640,27),0x2f378:(0x1001ba00,59)}[slot]
  u=self.app
  put(u,0x80000,0x70000,0,0x100000,*args)
  if data:u.mem_write(0x100000,data)
  u.reg_write(UC_X86_REG_ESP,0x80000)
  run(u,start,0x1001c70e)
  sp=u.reg_read(UC_X86_REG_ESP)
  desc=get(u,sp+4)
  c=bytes(u.mem_read(desc+20,u.mem_read(desc+12,1)[0]))
  self.forward(u,desc,c)
  assert c[0]==op,(c.hex(),op)
  if op==36:self.window=data
  if op==27:self.rows.append(self.fw.configure(self.window,data[0]))
  size=get(u,desc+16)
  if data:assert bytes(u.mem_read(get(u,desc+44),len(data)))==data
  u.reg_write(UC_X86_REG_EAX,0)
  u.reg_write(UC_X86_REG_ESP,sp+16)
  run(u,0x1001c711,0x70000)
  rc=u.reg_read(UC_X86_REG_EAX)
  self.events.append([c.hex(),len(data),size,0,rc,data.hex()])
  assert rc==0
