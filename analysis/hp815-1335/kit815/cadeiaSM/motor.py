import nativo
"""Reprodução em blocos das duas etapas do Scanner Maintenance 02747."""
from entrada import *
import csv,json
from concurrent.futures import ProcessPoolExecutor
def wizard(s,k,calc):
 z=0x710000; frame=0x790000
 assert s.r(z+0x1bf4)==o
 defaults=[float(s.string(a)) for a in [0x45e558,0x45e548,0x45e550]]
 assert defaults==[214,232,20]
 assert s.dd(z+0x12a0,3).tolist()==defaults and s.r(z+0x4644)==3
 s.w(frame+8,k);s.w(frame+16,k)
 fmt=s.r(0x45547c)
 for reg,v in [(UC_X86_REG_EBP,frame),(UC_X86_REG_ESI,0x735000 if calc else z),(UC_X86_REG_EBX,z if calc else fmt),(UC_X86_REG_EDI,fmt),(SP,top)]:s.set(reg,v)
 if calc:endpoints=[(0x4416b1,0x4416bb,0x4418d9),(0x4417ee,0x4417f8,0x4418d9)][k-1]
 else:endpoints=[(0x43f516,0x43f4e9,0x43f5c2),(0x43f5e0,0x43f593,0x43f5c2)][k-1]
 rc=[]
 hh=[s.u.hook_add(UC_HOOK_CODE,lambda u,*_:u.emu_stop(),begin=t,end=t) for t in endpoints]
 t=0x441613 if calc else 0x43f47a
 hh.append(s.u.hook_add(UC_HOOK_CODE,lambda u,*_:rc.append(s.get(AX)&255),begin=t,end=t))
 s.u.emu_start(0x4414f2 if calc else 0x43f38e,stop,timeout=110000000)
 pc=s.get(PC)
 for h in hh:s.u.hook_del(h)
 s.check()
 assert pc in endpoints and len(rc)==1,(hex(pc),rc)
 return rc[0],hex(pc),int(pc==endpoints[0])
Z=0x710000; F=0x790000; G=0x730000; RAW=0x754000; AVG=0x75c000; IMAGE=0x1a00000
SI=UC_X86_REG_ESI;DI=UC_X86_REG_EDI;BP=UC_X86_REG_EBP;BX=UC_X86_REG_EBX
class Assistente(SM):
 def api(s,u,p,n,d):
  slot=p-stop-0x1000+0x455000 if p<0x302000 else p
  name=imports.get(slot,'')
  sp=s.get(SP);ret=s.r(sp);arg=lambda j:s.r(sp+4*j)
  r=0
  if name=='fopen':
   if s.string(arg(2))==b'w':s.file=bytearray()
   r=0x3b00
  elif name=='fprintf':
   fmt=s.string(arg(2))
   j=3;vals=[]
   for c in re.findall(rb'%[-.0-9]*([dfsc])',fmt):
    if c==b'f':vals.append(s.dd(sp+4*j)[0]);j+=2
    elif c==b'd':vals.append(st.unpack('<i',s.read(sp+4*j,4))[0]);j+=1
    elif c==b's':vals.append(s.string(arg(j)));j+=1
    elif c==b'c':vals.append(arg(j));j+=1
   buf=fmt%tuple(vals);s.file.extend(buf);r=len(buf)
  elif name in ('fclose','fseek'):pass
  elif name=='ftell':r=len(s.file)
  elif name=='fread':
   assert arg(2)==1 and arg(3)==len(s.file)
   s.write(arg(1),bytes(s.file));r=len(s.file)
  elif name=='sscanf' and ret==0x4127aa:
   v=s.string(arg(1)).split();assert len(v)==8
   s.write(arg(3),v[0]+b'\0')
   for i,z in enumerate(v[1:]):
    if i<4:s.w(arg(4+i),int(z))
    else:s.write(arg(4+i),st.pack('<f',float(z)))
   s.npoints+=1;r=8
  else:return super().api(u,p,n,d)
  s.set(AX,r);s.set(SP,sp+4);s.set(PC,ret)
 def bloco(s,a,b):
  s.u.emu_start(a,b,timeout=15000000)
  s.check()
  assert s.get(PC)==b,(hex(s.get(PC)),hex(b))
 def abrir(s):
  s.npoints=0;s.file=bytearray();s.file2=[]
  for a in range(0x447150,0x447f51,0x80):s.call(a,until=a+14)
  s.call(0x40c370,ecx=G+0x4f0)
  s.dev=nativo.iniciar(s,G);s.w(Z+0x1e70,s.dev)
  assert s.call(0x409920)==o
  s.call(0x410110,ecx=Z+0x4688)
  s.w(Z+0x1c08,G,RAW,AVG);s.w(Z+0x1bf4,o)
  s.w(Z+0x4644,3)
  s.write(Z+0x12a0,st.pack('<3d',*[float(s.string(a)) for a in (0x45e558,0x45e548,0x45e550)]))
  def lib(u,p,n,d):
   sp=s.get(SP);s.set(PC,s.r(sp));s.set(SP,sp+4)
  s.u.hook_add(UC_HOOK_CODE,lib,begin=0x425b00,end=0x425b00)
  s.amostras=0
  def contador(u,p,n,d):s.amostras+=1
  for a in (0x412021,0x41214d):s.u.hook_add(UC_HOOK_CODE,contador,begin=a,end=a)
 def base(s,k=1):
  s.set(SP,top-0x4000);s.set(BP,F);s.set(SI,Z);s.set(DI,k);s.set(BX,Z);s.w(F+8,k,0,k)
 def marcador(s,a):
  s.base();s.w(F+8,0x757000);s.w(0x757000,0)
  s.write(IMAGE,a.tobytes());s.w(G+0x14f8,a.size,a.size,IMAGE);s.w(G+0x1518,1600,1600,a.shape[0]);s.w(G+0x1528,200,1)
  s.set(SI,G);s.bloco(0x423da3,0x424877)
  vers=s.r(G+0x4f4);nome=s.string(G+0x4fc);lab=s.dd(G+0x560,6).tolist()
  reg={'versao':vers,'IT8':nome.decode('latin1'),'Lab':lab,'limiar':s.r(G+0x1678)}
  if vers!=2 or nome!=b'IT8DATA.it8' or lab!=[95,0,0,21,0,0]:return reg,False
  s.set(BP,Z);s.bloco(0x43fe40,0x440185);reg["nativo"]=nativo.ler(s,G)
  if s.get(AX)!=G:return reg,False
  s.call(0x40a0a0,G+0x4fc,1)
  assert s.string(o+0xcb80)==nome
  return reg,True
 def branco(s,k,ver=False):
  s.base(k)
  if ver:s.bloco(0x43ef9d,0x43efd6)
  else:s.bloco(0x440b71,0x440b9e)
  return s.get(AX)
 def ler(s,k,a,ver=False):
  s.base(k);s.amostras=0;s.npoints=0
  h,w,c=a.shape;assert c==3
  s.write(IMAGE,a.tobytes());p=Z+0x60;s.w(p,a.size,a.size,IMAGE);s.w(p+0x20,w,w*3,h);s.w(p+0x30,dpi,2)
  s.set(DI,k if ver else Z+0x5aa4)
  fim=0x43f319 if ver else 0x440d54
  erro=0x43f623 if ver else 0x440dd6
  hook=s.u.hook_add(UC_HOOK_CODE,lambda u,*_:u.emu_stop(),begin=erro,end=erro)
  s.u.emu_start(0x43f253 if ver else 0x440c79,fim,timeout=14000000)
  s.u.hook_del(hook);s.check()
  pc=s.get(PC)
  assert pc in (fim,erro),hex(pc)
  if pc==erro:return None
  assert s.amostras==312,s.amostras
  loc=s.read(s.r(Z+0x4788),0x2400)
  if not ver:
   assert loc==s.read(RAW,0x2400)
   s.base(k);s.w(F+8,0,0,k)
   s.bloco(0x440f7c,0x440f93)
   s.bloco(0x440f9a,0x44119c)
   assert loc==s.read(AVG,0x2400)
   s.bloco(0x441340,0x4413c2)
  else:assert s.npoints==150,s.npoints
  assert loc==s.read(o+0xa628,0x2400)
  return sha(loc)
 def matriz(s,k):
  ptr=o+0x16ecd8+72*(k-1);m=s.dd(ptr,9).reshape(3,3)
  s.call(0x42e960,1,ptr,0,0,ecx=Z+0x2e8,until=0x42e9ba)
  rgb=np.frombuffer(s.read(s.get(SP)+0x10,18),'<i2').reshape(3,3)
  assert np.all(rgb==np.clip(np.trunc(m*256+.5),-512,511)),(m,rgb)
  return m,rgb
