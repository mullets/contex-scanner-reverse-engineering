import sys,struct as S,hashlib
sys.path.insert(0,'/tmp/emu')
from unicorn import *
from unicorn.x86_const import *
from pathlib import Path
import numpy as np
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=Path('CamAdjWz.dll').read_bytes()
assert sha(raw)=='ca92381c504c11322860f151a1ddfbeb1d4cf4003499e0a970d10087879bdc9a'
pe=S.unpack_from('<I',raw,60)[0];base=S.unpack_from('<I',raw,pe+52)[0]
assert base==0x10000000
o,q,v,F,host=0x210000,0x280000,0x290000,0x370000,0x390000
def trial(rgb,ppi=421,cam=0,ch=1,route='direct',verbose=False,lengths=(32040,32040,0,0)):
 u=Uc(UC_ARCH_X86,UC_MODE_32)
 u.mem_map(0,0x1000,3);u.mem_map(0x100000,0x700000,3);u.mem_map(0x800000,0x100000)
 u.mem_map(base,0x40000,3)
 u.mem_write(base,raw[:4096])
 for j in range(5):
  tag,size,rva,n,p=S.unpack_from('<8sIIII',raw,pe+248+40*j)
  u.mem_write(base+rva,raw[p:p+n])
  if j==0:assert (tag.strip(b'\0'),rva,p,size)==(b'.text',4096,4096,0x2da22)
 u.mem_protect(base+4096,0x2e000,5)
 def get(p):return S.unpack('<I',u.mem_read(p,4))[0]
 def w(p,x):u.mem_write(p,S.pack('<I',x))
 def reg(x):return u.reg_read(x)
 def call(addr,this,*args):
  for i,x in enumerate([0x800000,*args]):w(0x700000+i*4,x)
  for k,x in [(UC_X86_REG_ESP,0x700000),(UC_X86_REG_ECX,this),(UC_X86_REG_FPCW,895)]:u.reg_write(k,x)
  try:u.emu_start(addr,0x800000,count=15000000)
  except Exception: print('error',hex(reg(UC_X86_REG_EIP)),hex(get(reg(UC_X86_REG_ESP))));raise
  assert reg(UC_X86_REG_EIP)==0x800000
  return reg(UC_X86_REG_EAX)
 def api(i,code):
  addr=0x810000+256*(i%256)
  w(base+i,addr);u.mem_write(addr,bytes.fromhex(code))
 api(0x2f2b4,'83ec08 d93c24 668b0424 660d000c 6689442402 d96c2402 db5c2404 d92c24 83c404 58 c3')
 for i in [0x2f280,0x2f2c4,0x2f1c4]:api(i,'31c0 c3')
 api(0x2f188,'89c8 c3')
 api(0x2f070,'c20400');api(0x2f078,'c21800')
 u.mem_write(0x1003572c,b'log\0')
 for j,val in enumerate([2,6,0,1,0,0,0,0]):
  p=0x830000+16*j;w(v+100+4*j,p);u.mem_write(p,b'\xb8'+S.pack('I',val)+b'\xc3')
 api(0x2f364,'31c0 c3')
 reads=[]
 def device(u,pc,size,user):
  handle,buf,n,t,qual,out=S.unpack('<6I',u.mem_read(reg(UC_X86_REG_ESP)+4,24))
  reads.append((n,t,qual))
  data=rgb.astype('u1').tobytes() if t==0 else S.pack('>4H',*lengths)
  assert len(data)==n
  u.mem_write(buf,data);w(out,n)
 u.hook_add(UC_HOOK_CODE,device,begin=get(base+0x2f364),end=get(base+0x2f364))
 u.mem_protect(0x800000,0x100000,5)
 w(v,v+100);w(v+0x1d0,v+500);u.mem_write(v+508,S.pack('>I',ppi))
 w(v+0x1c8,v+800);u.mem_write(v+828,S.pack('>I',50400))
 call(0x100198a0,o);call(0x1001f660,q)
 w(host+0x254,o);w(host+0x258,q)
 for j,x in [(0x3fb8,F),(0x3ea0,q),(0x3ea4,v)]:w(o+j,x)
 for j,x in [(0x1c,64080),(0x154,ch),(0x158,cam),(0x18c,21360),(0x194,21360),(0x188,0x520000),(0x14,v),(0x24,32040),(0x28,32040),(0x38,21360),(0x48,ppi),(0x4c,2),(0x16c,0x560000),(0x170,0x570000)]:w(q+j,x)
 for i in range(3):
  p=0x300000+i*0x10000;w(q+0x15c+i*4,p);u.mem_write(p,b'\xbd'*21360)
 for k,t in [(0x358,q),(0x35c,v),(0x310,30),(0x314,10),(0x68,0x5a0000)]:w(F+k,t)
 def check():assert u.mem_read(base+4096,0x2e000)==raw[4096:0x2f000]
 w(q+0x18,64080);w(q+0x20,0x410000);w(q+0x38,0);w(q+0x1c,0)
 for j in range(4):w(q+0x24+j*4,0)
 assert call(0x1001fc50,q)==0
 assert reads==[(64080,0,0),(8,255,2)],reads
 assert [get(q+0x24+j*4) for j in range(4)]==list(lengths)
 assert get(q+0x38)==21360 and get(q+0x3c)==64080
 for i in range(3):
  assert bytes(u.mem_read(get(q+0x15c+i*4),21360))==rgb[:,i].astype('u1').tobytes()
 check()
 trace=[]
 def watch(u,access,addr,n,value,user):
  trace.append((hex(reg(UC_X86_REG_EIP)),hex(addr-o),value))
 def step(u,p,n,user):
  trace.append((hex(p),reg(UC_X86_REG_EAX),reg(UC_X86_REG_ECX),hex(reg(UC_X86_REG_EFLAGS))))
 for off in (0x34,0x10,0x3c):u.hook_add(UC_HOOK_MEM_WRITE,watch,begin=o+off,end=o+off+3)
 for pc in (0x1001a5d6,0x1001a5dc,0x1001a89e,0x1001a5e2,0x10019d5e):
  u.hook_add(UC_HOOK_CODE,step,begin=pc,end=pc)
 if route=='pre':
  call(0x1001e000,o);call(0x1001e640,o);w(o+0x3fb4,1)
 if route=='direct':ret=call(0x10019b00,o)
 elif route=='second':ret=call(0x100061a0,host)
 else:ret=call(0x10004630,host)&255
 if verbose:print(trace)
 check()
 return [ret,get(host+0x238),get(host+0x23c),get(o+16),get(o+20),get(o+0x3ea8),get(o+0x34),get(o+0x3c),get(o+4000+0x34),get(o+4000+0x3c),int(any(x[0]=='0x1001a5dc' for x in trace)),int(any(x[0]=='0x1001a89e' for x in trace)),int(any(x[0]=='0x1001a5e2' for x in trace)),sha(u.mem_read(base+4096,0x2da22))]
if __name__=='__main__':
 from raw import a
 for route in ['direct','wrapper','pre','second']:print(route,trial(a.reshape(-1,3),route=route,verbose=route=='direct'))
