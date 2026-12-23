"""Exercise actual Cam_Ajst.dll reference-loader branch after INI lookup.
Windows CRT/MFC and GUI display are simulated, no scanner or filesystem writes by DLL.
Usage: python loader_lab.py extracted_root deliver_dir
"""
import pathlib,sys,struct,re,hashlib,json,csv
from unicorn import *
from unicorn.x86_const import *
import pefile,numpy as np
ROOT=pathlib.Path(sys.argv[1]);OUT=pathlib.Path(sys.argv[2])
class Loader:
 def __init__(self,dll,ver):
  self.p=pefile.PE(str(dll));self.im=self.p.get_memory_mapped_image();self.u=u=Uc(UC_ARCH_X86,UC_MODE_32)
  u.mem_map(0x10000000,(len(self.im)+4095)&~4095);u.mem_write(0x10000000,self.im)
  u.mem_map(0x20000000,0x400000);u.mem_map(0x30000000,0x1000)
  self.esp=0x203e0000;self.obj=0x20002000;self.heap=0x20010000;self.fmt=0x30000000;self.delta=-0x10 if ver=='793' else 0
  self.hooks={self.fmt:'sprintf',0x10006070:'ctor',(0x1002ead0 if ver=='793' else 0x1002e980):'dtor',0x1003ad5a:'malloc',0x1003ab0e:'free',0x1003b016:'cookie',0x1003ad12:'message',0x100113a0:'report',0x10015340+self.delta:'display'}
  for i,(iat,name) in enumerate([(0x1003f15c,'fopen'),(0x1003f150,'fread'),(0x1003f158,'fseek'),(0x1003f154,'ftell'),(0x1003f14c,'fclose'),(0x1003f3dc,'find'),(0x1003f3d8,'getat'),(0x1003f140,'atoi'),(0x1003f144,'sprintf_s'),(0x1003f3e4,'assign')],1):
   a=0x30000000+i*16;self.hooks[a]=name;u.mem_write(iat,struct.pack('<I',a))
  u.hook_add(UC_HOOK_CODE,self.hook);self.ctx=u.context_save()
 def rd(self,a):return struct.unpack('<I',self.u.mem_read(a,4))[0]
 def cs(self,a):
  out=b''
  for j in range(0,2048):
   b=bytes(self.u.mem_read(a+j,1))
   if b==b'\0':return out
   out+=b
  raise ValueError('unterminated string')
 def put(self,a,b):self.u.mem_write(a,b+b'\0')
 def hook(self,u,a,size,_):
  if a not in self.hooks:return
  name=self.hooks[a];st=u.reg_read(UC_X86_REG_ESP);ret=self.rd(st);arg=lambda i:self.rd(st+4+i*4);rv=0;pop=0
  if name in ('sprintf','sprintf_s'):
   dst=arg(0)
   if name=='sprintf_s':fmt=self.cs(arg(2));n=3
   else:fmt=self.cs(arg(1));n=2
   vals=[]
   for spec in re.findall(rb'%(?:s|c|d)',fmt):
    vals.append(self.cs(arg(n)) if spec==b'%s' else arg(n));n+=1
   v=fmt%tuple(vals);self.put(dst,v);rv=len(v)
  elif name=='fopen':self.trace.append(['open',self.cs(arg(0)).decode('latin1')]);self.pos=0;rv=1 if self.raw is not None else 0
  elif name=='fread':
   dst,s,n,_= [arg(i) for i in range(4)];length=s*n; b=self.raw[self.pos:self.pos+length];u.mem_write(dst,b);self.pos+=len(b);rv=len(b)//s if s else 0;self.trace.append(['read',length,len(b)])
  elif name=='fseek':
   off=arg(1); off=off-2**32 if off>=2**31 else off; wh=arg(2);self.pos=([0,self.pos,len(self.raw)][wh])+off;self.trace.append(['seek',off,wh,self.pos])
  elif name=='ftell':rv=self.pos
  elif name=='fclose':pass
  elif name=='ctor':self.txt=b'';rv=u.reg_read(UC_X86_REG_ECX)
  elif name=='dtor':pass
  elif name=='assign':self.txt=self.cs(arg(0));self.trace.append(['assign',len(self.txt)]);rv=u.reg_read(UC_X86_REG_ECX);pop=4
  elif name=='find':rv=self.txt.find(self.cs(arg(0)),arg(1));pop=8;self.trace.append(['find',self.cs(arg(0)).decode('latin1'),rv])
  elif name=='getat':
   ix=arg(0);pop=4
   if ix>=len(self.txt):raise ValueError('CString index beyond supplied text')
   rv=self.txt[ix]
  elif name=='atoi':
   m=re.match(rb'\s*([+-]?\d+)',self.cs(arg(0)));rv=int(m.group(1)) if m else 0
  elif name=='malloc':
   n=arg(0);self.trace.append(['alloc',n])
   if n>0x100000 or self.heap+n>0x203d0000:raise ValueError('allocation outside lab limit')
   rv=self.heap;allocated=((n+15)&~15)+16;u.mem_write(rv,b'\0'*allocated);self.heap+=allocated
  elif name=='free':pass
  elif name=='cookie':rv=u.reg_read(UC_X86_REG_EAX)
  elif name in ('report','message'):
   self.trace.append([name,self.cs(arg(0)).decode('latin1')])
  elif name=='display':
   ptr,n=arg(0),arg(1);self.disp=bytes(u.mem_read(ptr,n));self.trace.append(['display_handoff',n]);pop=8
  u.reg_write(UC_X86_REG_EAX,rv&0xffffffff);u.reg_write(UC_X86_REG_ESP,st+4+pop);u.reg_write(UC_X86_REG_EIP,ret)
 def run(self,raw,ref):
  self.raw=raw; self.trace=[];self.disp=None;self.heap=0x20010000;self.pos=0;u=self.u;u.context_restore(self.ctx)
  u.mem_write(self.obj,b'\0'*0x1000);u.mem_write(self.esp-0x2000,b'\0'*0x4000)
  self.put(self.esp+0x6b8,ref.encode());self.put(self.esp+0x7bc,b'C:\\Program Files\\Contex\\SCANtest\\')
  u.reg_write(UC_X86_REG_ESP,self.esp);u.reg_write(UC_X86_REG_ESI,self.obj);u.reg_write(UC_X86_REG_EDI,self.fmt)
  end=0x10015dd6+self.delta
  try:
   u.emu_start(0x100159af+self.delta,end,count=2000000)
   done=u.reg_read(UC_X86_REG_EIP)==end;r=u.reg_read(UC_X86_REG_EAX)&255
   n=self.rd(self.obj+0x310);buf=[]
   if self.disp is not None:
    for ix in (0x31c,0x320,0x324):buf.append(bytes(u.mem_read(self.rd(self.obj+ix),n)))
    # Oracle comparison uses file header DataPointer; actual file offsets were computed by native code.
    m=re.search(rb'DataPointer=\s*(\d+)',raw[:100]);payload=raw[int(m.group(1)):] if m else b''
    match=len(payload)==3*n and all(payload[i::3]==v for i,v in enumerate(buf)) and self.disp==buf[1]
   else:match=None
   return dict(completed=done,return_al=r,display_pixels=n,display_rgb_exact=match,camera_offsets=[self.rd(self.obj+0x3c0+i*4) for i in range(7)] if self.disp is not None else None,trace=self.trace)
  except Exception as e:return dict(completed=False,error=str(e),ip=hex(u.reg_read(UC_X86_REG_EIP)),trace=self.trace)
if __name__=='__main__':
 results=[]
 for ver in ('793','796'):
  p=next(ROOT.glob('SCANtest'+ver+'-*'))/'inner';n=Loader(p/'TargetDir/Cam_Ajst.dll',ver)
  tests=[(f.name,f.read_bytes(),f.name) for f in sorted(p.rglob('*')) if f.suffix.lower()=='.con']
  tests += [(f.name,f.read_bytes(),'G6C1W36_OpticalAdjustpattern.CON') for f in sorted((OUT/'LAB_NAO_INSTALAR').glob('*.con'))]
  tests += [(f.name,f.read_bytes(),'G6C1W36_OpticalAdjustpattern.CON') for f in sorted((OUT/'folhas').glob('*.pdf'))]
  if len(sys.argv)>3:tests += [(f.name,f.read_bytes(),'G6C1W36_OpticalAdjustpattern.CON') for f in sorted(pathlib.Path(sys.argv[3]).glob('*.con'))]
  sample=(OUT/'LAB_NAO_INSTALAR'/'LAB_G02_N7500.con').read_bytes()
  for label,old,new in [('wrong_generation',b'Generation=6',b'Generation=9'),('wrong_width_inches',b'43200',b'30000'),('wrong_camera_pix',b'CameraAPix=22500',b'CameraAPix=21000'),('wrong_camera_count',b'CameraCount=1',b'CameraCount=2'),('wrong_width_field',b'Width=22500',b'Width=99999'),('missing_camera_pix',b'CameraAPix=',b'CameraZPix='),('missing_marker',b'[Oscilloscope]',b'[NotReference]')]:
   tests.append(('MUT_'+label,sample.replace(old,new,1),'G6C1W36_OpticalAdjustpattern.CON'))
  tests += [('missing',None,'G6C1W36_OpticalAdjustpattern.CON')]
  for name,data,ref in tests:
   r=n.run(data,ref);results.append(dict(version=ver,input=name,**r));print(ver,name,r.get('completed'),r.get('return_al'),r.get('display_rgb_exact'),r.get('error'))
 (OUT/'qa'/'loader_results.json').write_text(json.dumps(results,indent=2))
