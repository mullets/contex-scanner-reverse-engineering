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
frame=0x210000
v,q,host,o=[frame+x for x in (0x24,0x244,0x5e0,0xa28)]
def trial(rgb,ppi=421,cam=0,cycles=2,route='padrao',verbose=False,lengths=(32040,32040,0,0)):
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
  addr=0x810000+64*(i-0x2f000)
  w(base+i,addr);u.mem_write(addr,bytes.fromhex(code))
 api(0x2f2b4,'83ec08 d93c24 668b0424 660d000c 6689442402 d96c2402 db5c2404 d92c24 83c404 58 c3')
 for i in [0x2f280,0x2f2c4,0x2f1c4]:api(i,'31c0 c3')
 api(0x2f188,'89c8 c3')
 api(0x2f070,'c20400');api(0x2f078,'c21800')
 u.mem_write(0x1003572c,b'log\0')
 for i in (0x2f374,0x2f378,0x2f350,0x2f35c,0x2f358,0x2f370,0x2f368,0x2f360):api(i,'31c0 c3')
 api(0x2f084,'c20400')
 api(0x2f364,'31c0 c3')
 reads=[]
 def device(u,pc,size,user):
  handle,buf,n,t,qual,out=S.unpack('<6I',u.mem_read(reg(UC_X86_REG_ESP)+4,24))
  reads.append((n,t,qual))
  data=rgb.astype('u1').tobytes() if t==0 else S.pack('>4H',*lengths)
  assert len(data)<=n
  u.mem_write(buf,data);w(out,len(data))
 u.hook_add(UC_HOOK_CODE,device,begin=get(base+0x2f364),end=get(base+0x2f364))
 api(0x2f114,'89c8 c3')
 api(0x2f258,'c3')
 w(base+0x2f2a0,get(base+0x2f258));api(0x2f29c,'31c0 c3')
 api(0x2f080,'8b44240c c21000')
 api(0x2f048,'31c0 c21000')
 api(0x2f04c,'31c0 c21800')
 api(0x2f07c,'b810000000 c20c00')
 heap=0x450000
 allocs=[]
 def runtime(u,pc,n,d):
  nonlocal heap
  sp=reg(UC_X86_REG_ESP)
  if pc==get(base+0x2f258):
   size=get(sp+4);allocs.append(size)
   u.reg_write(UC_X86_REG_EAX,heap);heap+=(size+31)&~15
   assert heap<0x600000
  else:u.mem_write(get(sp+8),b'C:\\HP\\SCANtst6.exe\0')
 for slot in [0x2f258,0x2f07c]:
  pc=get(base+slot);u.hook_add(UC_HOOK_CODE,runtime,begin=pc,end=pc)
 u.mem_protect(0x800000,0x100000,5)
 u.hook_add(UC_HOOK_MEM_INVALID,lambda u,t,a,*args: print(hex(reg(UC_X86_REG_EIP)),hex(a),hex(get(reg(UC_X86_REG_ESP)))))
 def span(a,b):
  u.ctl_flush_tb()
  u.emu_start(a,b,count=15000000)
  assert reg(UC_X86_REG_EIP)==b,(hex(reg(UC_X86_REG_EIP)),reads)
 def setreg(k,x):u.reg_write(k,x)
 setreg(UC_X86_REG_ESP,frame);setreg(UC_X86_REG_FPCW,895)
 w(frame+0xd898,1)
 span(0x100038c9,0x1000397b)
 assert [get(p) for p in (v,host+0x254,host+0x258,o+0x3ea0,o+0x3ea4,q+0x14)]==[0x10030150,o,q,q,v,v]
 assert [get(x) for x in (host+0x25c,q+0x154,q+0x158,q+0x194,o+0x3fb8)]==[1,1,0,0,0]
 # Simulated cached scanner inquiry pages, not fabricated camera vtable returns.
 w(v+0x1c0,0x380000);u.mem_write(0x380004,b'\x40');u.mem_write(0x380031,b'\x06')
 u.mem_write(0x380010,b'hp 815mfp       ')
 w(v+0x1c4,0x383000);u.mem_write(0x38301c,b"1335");assert call(0x10028540,v)==1335
 w(v+0x1c8,0x381000);u.mem_write(0x381013,b'\x02');u.mem_write(0x38101c,S.pack('>I',50400))
 w(v+0x1d0,0x382000);u.mem_write(0x382008,S.pack('>I',ppi))
 assert [call(get(get(v)+k),v) for k in [0,4,12,16]]==[2,6,1,0]
 def check():assert u.mem_read(base+4096,0x2e000)==raw[4096:0x2f000]
 check()
 trace=[]
 def watch(u,access,addr,n,value,user):
  trace.append((hex(reg(UC_X86_REG_EIP)),hex(addr-o),value))
 def step(u,p,n,user):
  trace.append((hex(p),reg(UC_X86_REG_EAX),reg(UC_X86_REG_ECX),hex(reg(UC_X86_REG_EFLAGS))))
 for off in (0x34,0x10,0x3c):u.hook_add(UC_HOOK_MEM_WRITE,watch,begin=o+off,end=o+off+3)
 for pc in (0x1001a5d6,0x1001a5dc,0x1001a89e,0x1001a5e2,0x10019d5e):
  u.hook_add(UC_HOOK_CODE,step,begin=pc,end=pc)
 ui=frame+0x51f0
 setreg(UC_X86_REG_ESP,frame)
 span(0x100039ce,0x10003a04)
 assert get(ui+0x82e8)==host and get(ui+0x948)==q
 setreg(UC_X86_REG_ECX,ui)
 if cam:span(0x100114a0,0x100114cb)
 else:span(0x10011420,0x10011443)
 assert get(q+0x158)==cam
 setreg(UC_X86_REG_ESI,ui)
 span(0x1000c22e,0x1000c27e)
 assert get(ui+0x190)==host
 w(0x700000,0x800000);w(0x700004,ui+0x180);setreg(UC_X86_REG_ESP,0x700000)
 span(0x10003b30,0x10003f7e)
 worker=u.context_save()
 setreg(UC_X86_REG_ECX,ui);setreg(UC_X86_REG_ESP,0x680000)
 span(0x1000e8a0,0x1000e8c2)
 setreg(UC_X86_REG_ESP,0x680000);setreg(UC_X86_REG_EDI,10)
 span(0x1000ea40,0x1000ea6e)
 assert get(host+0x248)==10
 u.context_restore(worker)
 results=[]
 def probe(u,p,n,d):
  results.append((hex(p),reg(UC_X86_REG_EAX)&255,sum(b!=0 for b in u.mem_read(get(q+0x160),10680))))
 for pc in (0x100207b8,0x10005d3e,0x10005d60,0x10005dbc):
  u.hook_add(UC_HOOK_CODE,probe,begin=pc,end=pc)
 span(0x10003f7e,0x10003d58);span(0x10003d58,0x10003f7e)
 check()
 return [next(r[1] for r in results if r[0]=='0x10005d3e'),*S.unpack('<2i',u.mem_read(q+0x1a8,8)),*S.unpack('<2i',u.mem_read(q+0x198,8)),get(host+0x340)&255,get(host+0x238+cam*4),results]
if __name__=='__main__':
 from audit import raster,a,csv
 with open('controle.csv','w') as h:
  writer=csv.writer(h);writer.writerow('perfil camera AL A1 B1 A2 B2 flag resposta eventos'.split())
  for n,z in [('HP',a.astype('u1').reshape(-1,3)),('R03',raster(1200,.06,'con'))]+[(str(i),np.full((21360,3),i,'u1')) for i in (0,128,255)]+[('papel',np.where(raster(1200,.06,'con')>0,195,0).astype('u1'))]:
   for cam in (0,1):
    writer.writerow([n,cam,*trial(z,cam=cam)]);h.flush()
