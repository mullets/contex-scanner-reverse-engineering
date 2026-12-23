"""Execute SM3185 colour extraction, native matrix fit, and native Delta E.
No scanner. Parsed reference records and acquired RGB array are injected; CRT stubs only."""
import sys,struct,math,json,hashlib
from pathlib import Path
import numpy as np,pefile
from unicorn import *
from unicorn.x86_const import *
SHA='aa18b952b3f8cb5307de1ee82ab98610ad8e21bcb1a8f80802984aa39e4385cc'
AX,CX,DX,SP,PC=UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_EDX,UC_X86_REG_ESP,UC_X86_REG_EIP
O,STACK,STOP=0x800000,0x2f0000,0x300000
class VM:
 def __init__(self,exe):
  raw=Path(exe).read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
  pe=pefile.PE(data=raw);self.u=u=Uc(UC_ARCH_X86,UC_MODE_32)
  for p,n in [(0,0x4000),(0x100000,0x220000),(0x400000,0xb0000),(0x700000,0x2900000)]:u.mem_map(p,n)
  u.mem_write(0x400000,pe.get_memory_mapped_image());self.api={};self.heap=0xc00000;self.stubs=[];self.errors=[]
  for lib in pe.DIRECTORY_ENTRY_IMPORT:
   for i in lib.imports:
    p=STOP+0x1000+len(self.api)*16;self.api[p]=i.name.decode() if i.name else str(i.ordinal);self.w(i.address,p)
  for p in (0x41da20,0x460fb6,0x460fc2,0x460fbc,0x460fce,0x461490):u.hook_add(UC_HOOK_CODE,self.hook,begin=p,end=p)
  u.hook_add(UC_HOOK_CODE,self.hook,begin=STOP+0x1000,end=STOP+0x6000)
  u.hook_add(UC_HOOK_MEM_INVALID,self.bad)
  u.reg_write(UC_X86_REG_FPCW,0x37f);u.reg_write(UC_X86_REG_FPTAG,65535);u.reg_write(UC_X86_REG_FPSW,0)
 def w(self,p,*v):self.u.mem_write(p,struct.pack('<'+'I'*len(v),*[x&0xffffffff for x in v]))
 def r(self,p):return struct.unpack('<I',self.u.mem_read(p,4))[0]
 def d(self,p):return struct.unpack('<d',self.u.mem_read(p,8))[0]
 def c(self,p,n=4096):
  out=bytearray()
  for i in range(n):
   v=self.u.mem_read(p+i,1)[0]
   if not v:break
   out.append(v)
  return bytes(out)
 def bad(self,u,t,p,*a):self.errors.append([hex(p),hex(u.reg_read(PC))]);return False
 def fp(self,i):
  m,e=self.u.reg_read(UC_X86_REG_FP0+i)
  return math.ldexp(float(m)*(-1 if e>>15 else 1),(e&32767)-16383-63)
 def fpw(self,i,v):
  if v==0:m=e=0
  else:
   f,e=math.frexp(abs(v));m=int(f*2**64);e=e-1+16383+(32768 if v<0 else 0)
  self.u.reg_write(UC_X86_REG_FP0+i,(m,e))
 def hook(self,u,p,size,d):
  sp=u.reg_read(SP);a=lambda n:self.r(sp+4*n);ret=a(0);name=self.api.get(p,'');v=0;pop=0
  if p==0x41da20:name='diagnostic_log';v=1
  elif p in (0x460fb6,0x460fc2) or name=='free':name='free'
  elif p in (0x460fbc,0x460fce) or name=='malloc':
   name='malloc';v=self.heap;self.heap+=(a(1)+31)&~15
  elif name=='sprintf':
   f=self.c(a(2))
   if f==b'%c%d':s=bytes([a(3)])+str(a(4)).encode()
   elif f==b'GS%d':s=b'GS'+str(a(3)).encode()
   else:s=b'' # diagnostic-only messages
   u.mem_write(a(1),s+b'\0');v=len(s)
  elif name=='strncmp':
   x,y=self.c(a(1),a(3)),self.c(a(2),a(3));v=(x>y)-(x<y)
  elif name=='atoi':
   try:v=int(self.c(a(1)))
   except ValueError:v=0
  elif name=='memset':v=a(1);u.mem_write(v,bytes([a(2)&255])*a(3))
  elif name in ('memcpy','memmove'):v=a(1);u.mem_write(v,bytes(u.mem_read(a(2),a(3))))
  elif name=='_CIpow':
   sw=u.reg_read(UC_X86_REG_FPSW);t=(sw>>11)&7;t1=(t+1)&7
   exponent,base=self.fp(t),self.fp(t1);self.fpw(t1,math.pow(base,exponent));u.reg_write(UC_X86_REG_FPSW,(sw&~0x3800)|(t1<<11))
  elif p==0x461490:
   name='ftol';sw=u.reg_read(UC_X86_REG_FPSW);t=(sw>>11)&7;v=int(self.fp(t));u.reg_write(DX,(v>>32)&0xffffffff);u.reg_write(UC_X86_REG_FPSW,(sw&~0x3800)|(((t+1)%8)<<11))
  else:raise RuntimeError(('unhandled',hex(p),name,hex(ret)))
  self.stubs.append(name);u.reg_write(AX,v&0xffffffff);u.reg_write(SP,sp+4+pop);u.reg_write(PC,ret)
 def call(self,addr,*args,cx=O,count=100000000):
  self.w(STACK,STOP,*args);self.u.reg_write(SP,STACK);self.u.reg_write(CX,cx)
  self.u.emu_start(addr,STOP,count=count)
  if self.u.reg_read(PC)!=STOP:raise RuntimeError('budget',hex(self.u.reg_read(PC)))
  return self.u.reg_read(AX)&255
def reference(path):
 out=[]
 for line in Path(path).read_text().splitlines():
  v=line.split()
  if len(v)==9:
   try:nums=list(map(float,v[1:]))
   except ValueError:continue
   out.append((v[0],nums))
 assert len(out)==288
 return out
def records(vm,p,rows):
 for i,(name,nums) in enumerate(rows):
  q=p+i*56;vm.u.mem_write(q+24,struct.pack('<3f',*nums[3:6]));vm.u.mem_write(q+44,name.encode()+b'\0')
def run(exe,rows,patches,mode):
 vm=VM(exe);u=vm.u;target=O+0x10000;rgb=O+0x20000;ref=O+0x30000
 # CFindIT8 layout is same as native detector in R10.
 values=np.zeros((16,24,3),dtype='<f8')
 for i,(n,v) in enumerate(rows):
  row,col=(14,int(n[2:])) if n.startswith('GS') else (ord(n[0])-64,int(n[1:]))
  values[row,col]=patches[i]
 u.mem_write(rgb,values.tobytes());vm.w(target+0x100,rgb)
 ret={};fault=None;trace=[]
 def mark(u,p,size,d):trace.append(hex(p))
 for a in (0x41ee27,0x41f100,0x41eb10):u.hook_add(UC_HOOK_CODE,mark,begin=a,end=a)
 try:
  ret['constructor']=vm.call(0x41e9e0)
  records(vm,ref,rows);vm.w(O+0x190,ref,len(rows));vm.w(O,1)
  ret['extract']=vm.call(0x41e210,target,mode)
  ret['datasets']=vm.r(O+0x1a4)
  ret['delta']=vm.call(0x41eb10);ret['mean_delta_E']=vm.d(O+0x50)
  ret['fit_return']=vm.call(0x41f100,mode)
 except Exception as e:fault=str(e)
 ret.update(trace=trace,fault=fault,pc=hex(u.reg_read(PC)),stubs=sorted(set(vm.stubs)),errors=vm.errors)
 for n,off in [('measured',0x19c),('reference',0x1a0)]:
  if vm.r(O+off) and ret.get('datasets',0):
   p=vm.r(O+off);ret[n]=[{'name':vm.c(p+i*56+44).decode(),'RGB':list(struct.unpack('<3f',u.mem_read(p+i*56,12))),'Lab':list(struct.unpack('<3f',u.mem_read(p+i*56+24,12)))} for i in range(ret['datasets'])]
 ret['object_doubles']=list(struct.unpack('<11d',u.mem_read(O+8,88)))
 return ret
if __name__=='__main__':
 exe,ref,source,out=sys.argv[1:5];rows=reference(ref)
 src=json.load(open(source));x=next(k for k in src if k['rev']=='R11' and k['case']=='linear');rgb=x['patches']
 results=[]
 for mode in [0,1]:
  r=run(exe,rows,rgb,mode);r['mode']=mode;results.append(r);print({k:v for k,v in r.items() if k not in ['measured','reference']},flush=True)
 Path(out).write_text(json.dumps(results,indent=2))
