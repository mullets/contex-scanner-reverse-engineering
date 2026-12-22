import numpy as np, math,struct as st,sys,hashlib,pefile,re
from pathlib import Path
from unicorn import *
from unicorn.x86_const import *
raw=Path('SM.exe').read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(raw)=='ec2e487179c9e592dfaed2f1ea43a05435c10a98427e341ca487f34bac520b70'
ref=Path('it8data.it8').read_bytes()
assert sha(ref)=='d0ba3a13845e3bc9d638622a388d4320ebedabb4c7e2f4ad305a531f401b2c5e'
imports={y.address:(y.name.decode() if y.name else x.dll.decode()+str(y.ordinal)) for x in pefile.PE(data=raw).DIRECTORY_ENTRY_IMPORT for y in x.imports}
AX,CX,DX,SP,PC=UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_EDX,UC_X86_REG_ESP,UC_X86_REG_EIP
o=0x800000;top=0x2f0000;stop=0x300000
class SM:
 def __init__(s,verbose=False):
  s.verbose=verbose;s.log=[];s.n=0;s.heap=0xc00000;s.trace=[];s.steps=[]
  u=s.u=Uc(UC_ARCH_X86,UC_MODE_32)
  for a,n in [(0,0x4000),(0x100000,0x200000),(stop,0x10000),(0x400000,0xb0000),(0x700000,0x2800000)]:u.mem_map(a,n)
  u.mem_write(0x400000,raw[:0x65000]);u.mem_write(0x466000,raw[0x65000:]);u.mem_protect(0x401000,0x54000,5)
  s.get=u.reg_read;s.set=u.reg_write;s.write=u.mem_write
  for a in imports:
   p=stop+0x1000+a-0x455000
   s.w(a,p)
  s.w(0x455410,0x3500,0x3510);s.w(0x3500,0,0x60);s.w(0x3510,0,0x58)
  s.w(0x3800,0x3880);s.w(0x38a0,0x303000)
  s.w(0x455458,0x3900)
  u.hook_add(UC_HOOK_CODE,s.api,begin=stop+0x1000,end=stop+0x2000)
  u.hook_add(UC_HOOK_MEM_INVALID,s.bad)
  for p in (0x41aff0,0x452156,0x452150,0x409b50,0x40a0f0,0x40a830,0x303000,0x452342,0x448140):
   u.hook_add(UC_HOOK_CODE,s.api,begin=p,end=p)
  for p in (0x40aa54,0x40aa75,0x40aab8,0x40ab2c,0x40ab66,0x44d4b9,0x44d4d2,0x44d4eb,0x40a980,0x40ae10,0x44a9df,0x44a8ea,0x44aeaf,0x448680):
   u.hook_add(UC_HOOK_CODE,s.see,begin=p,end=p)
  s.set(UC_X86_REG_FPCW,0x37f);s.set(UC_X86_REG_FPTAG,65535);s.set(UC_X86_REG_FPSW,0)
 def see(s,u,a,n,d):
  s.steps.append((hex(a),s.get(AX)&255,s.n))
  if s.verbose and a!=0x44aeaf:print(s.steps[-1])
 def bad(s,u,t,a,*args):
  print('bad',hex(a),hex(s.get(PC)),hex(s.r(s.get(SP))),s.n);return False
 def r(s,p):return int.from_bytes(s.u.mem_read(p,4),'little')
 def w(s,p,*v):s.write(p,st.pack('<'+'I'*len(v),*[x&0xffffffff for x in v]))
 def read(s,a,n):return bytes(s.u.mem_read(a,n))
 def dd(s,a,n=1):return np.frombuffer(s.read(a,n*8),'<f8')
 def string(s,a):return s.read(a,512).split(b'\0',1)[0]
 def alloc(s,n):
  p=s.heap;s.heap+=(n+31)&~15;assert s.heap<0x2f00000;return p
 def api(s,u,p,n,d):
  a=(p-stop-0x1000+0x455000) if p<0x302000 else p
  sp=s.get(SP);ret=s.r(sp);arg=lambda i:s.r(sp+4*i)
  name=imports.get(a,'')
  cx=s.get(CX);v=0;pop=0
  if a in (0x452156,0x4552f8,0x455504):v=s.alloc(arg(1))
  elif a in (0x452150,0x4552fc,0x4554fc):pass
  elif a==0x41aff0:
   s.log.append(s.string(arg(1)).decode('latin1')[:70])
   if s.verbose:print(s.log[-1])
  elif a==0x448140:v=cx
  elif a==0x452342:v=1;pop=4  # Carregamento do texto para a interface.
  elif a==0x303000:
   s.n=0;v=arg(1);pop=16
  elif a==0x455450:
   assert s.string(arg(1)).lower().endswith(b'it8data.it8')
   s.n=0;v=1;pop=0
  elif a==0x4553c8:raise ValueError(hex(ret),s.string(arg(1)),s.n)
  elif name.startswith('??0') or name.startswith('?_Init'):
   pop={0x4553ec:12,0x455428:16,0x4553f0:0,0x455430:0,0x455454:8,0x455438:0,0x455440:0,0x45543c:0,0x455400:0}[a];v=cx
   if a==0x455454 and arg(1):s.w(cx+0x50,arg(1))
   if a==0x4553ec:s.w(cx+0x88,0x3800)
  elif a in (0x45538c,0x4553e0):pass
  elif a==0x455424:pop=8
  elif name.startswith('?widen'):v=arg(1);pop=4
  elif name.startswith('?getline'):
   line=ref.splitlines()[s.n];s.n+=1
   assert len(line)<arg(2)
   s.write(arg(1),line+b'\0');v=cx;pop=12
  elif name=='strncmp':
   l,r=(s.string(arg(i))[:arg(3)] for i in (1,2));v=(l>r)-(l<r)
  elif name=='strncpy':
   m=arg(3);assert m<100000
   v=arg(1);s.write(v,s.string(arg(2))[:m].ljust(m,b'\0'))
  elif name=='atoi':
   m=re.match(rb'\s*([+-]?\d+)',s.string(arg(1)));v=int(m[1]) if m else 0
  elif name=='sprintf':s.write(arg(1),b'\0')
  elif a in (0x409b50,0x40a0f0):
   # Metadata for diagnostic logging only (Windows date and scanner identification).
   v=1;pop=4
  elif a==0x40a830:
   # Suppress optional diagnostic text file output.
   v=1;pop=16
  elif name=='qsort':
   q,k,b,cmp=[arg(i) for i in (1,2,3,4)]
   assert b==320 and cmp==0x446200 and 0<k<1000
   mat=np.frombuffer(s.read(q,b*k),'<f8').reshape(k,-1)
   s.write(q,mat[np.argsort(-mat[:,1],kind='stable')].tobytes())
  elif name in ('_CIpow','_ftol'):
   sw=s.get(UC_X86_REG_FPSW);t=(sw>>11)&7
   def fp(j):
    m,e=s.get(UC_X86_REG_FP0+j)
    return math.ldexp(float(m)*(-1 if e>>15 else 1),(e&32767)-16383-63)
   j=(t+1)%8
   if name=='_CIpow':
    y=math.pow(fp(j),fp(t));m,e=math.frexp(abs(y))
    s.set(UC_X86_REG_FP0+j,(int(m*2**64),((e+16382) if y else 0)+(32768 if y<0 else 0)))
   else:
    v=int(fp(t));s.set(DX,(v>>32)&0xffffffff)
   s.set(UC_X86_REG_FPSW,(sw&~0x3800)|(j<<11))
  elif name in ('isalpha','isspace','isdigit'):v=int(getattr(bytes([arg(1)&255]),name)())
  elif name=='sscanf':
   assert s.string(arg(2)).split()==[b"%lf"]*8
   for i,f in enumerate(s.string(arg(1)).split()[:8]):s.write(arg(3+i),st.pack("<d",float(f)));v+=1
  else:raise ValueError(hex(a),name,hex(ret),hex(cx),s.n)
  s.set(AX,v&0xffffffff);s.set(SP,sp+4+pop);s.set(PC,ret)
 def check(s):
  assert s.read(0x401000,0x54000)==raw[4096:0x55000] and Path('SM.exe').read_bytes()==raw
 def call(s,pc,*args,ecx=o,until=stop):
  s.w(top,stop,*args)
  s.set(SP,top);s.set(CX,ecx)
  s.u.emu_start(pc,until,timeout=40000000)
  s.check()
  assert s.get(PC)==until,(hex(s.get(PC)),s.n)
  return s.get(AX)
 def init(s):
  for pc in range(0x447150,0x447f51,0x80):s.call(pc,until=pc+14)
  assert s.call(0x409920)==o
  s.write(0x780000,b'IT8DATA.it8\0')
  s.call(0x40a0a0,0x780000,1)
