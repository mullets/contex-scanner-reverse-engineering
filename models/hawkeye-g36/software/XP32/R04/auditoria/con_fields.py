"""Emulate native field extraction functions of Cam_Ajst.dll with CString/CRT stubs.
Actual CON files exercised; mutated headers in memory only, never installed or saved as targets."""
import csv,json,sys,struct,re,collections,hashlib
from pathlib import Path
import pefile
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import *
ROOT=Path(sys.argv[1]);OUT=Path(sys.argv[2])
fields={'DataPointer':0x10006140,'CameraAPix':0x10006390,'CameraBPix':0x10006420,'CameraCPix':0x100064b0,'CameraDPix':0x10006540,'CameraCount':0x100065d0,'Generation':0x10006750,'Length':0x100068b0,'ScannerWidth(1/1200)':0x10006940,'Width':0x100069d0}
def atoi(s):
 m=re.match(rb'\s*([+-]?\d+)',s)
 return int(m.group(1)) if m else 0
class Native:
 def __init__(self,p):
  self.p=pefile.PE(str(p));im=self.p.get_memory_mapped_image();self.u=u=Uc(UC_ARCH_X86,UC_MODE_32);base=self.p.OPTIONAL_HEADER.ImageBase;u.mem_map(base,(len(im)+4095)&~4095);u.mem_write(base,im)
  self.mem=0x20000000;u.mem_map(self.mem,0x20000);self.fn=0x30000000;u.mem_map(self.fn,0x1000);self.end=self.fn+0x800
  self.stubs={0x1003f3dc:'find',0x1003f3d8:'getat',0x1003f140:'atoi'}
  for i,(iat,name) in enumerate(self.stubs.items()):
   u.mem_write(iat,struct.pack('<I',self.fn+i*16))
  self.hooks={self.fn+i*16:name for i,name in enumerate(self.stubs.values())}
  u.hook_add(UC_HOOK_CODE,self.hook,begin=self.fn,end=self.fn+0x1000);self.ctx=u.context_save()
 def rd(self,p):return struct.unpack('<I',self.u.mem_read(p,4))[0]
 def cstr(self,p):return bytes(self.u.mem_read(p,min(1024,4096-p%4096))).split(b'\0')[0]
 def hook(self,u,a,size,data):
  if a not in self.hooks:return
  st=u.reg_read(UC_X86_REG_ESP);name=self.hooks[a];arg=self.rd(st+4)
  if name=='find':
   start=self.rd(st+8);rv=self.data.find(self.cstr(arg),start);pop=8
  elif name=='getat':
   if arg>=len(self.data):
    self.oob=arg;u.emu_stop();return
   rv=self.data[arg];pop=4
  else:rv=atoi(self.cstr(arg));pop=0
  u.reg_write(UC_X86_REG_EAX,rv&0xffffffff);u.reg_write(UC_X86_REG_ESP,st+4+pop);u.reg_write(UC_X86_REG_EIP,self.rd(st))
 def run(self,data,field):
  self.data=data.split(b'\0')[0];self.oob=None;u=self.u;u.context_restore(self.ctx);obj=self.mem+0x1000;out=self.mem+0x9000;esp=self.mem+0x1f000
  u.mem_write(obj,b'\0'*8192);u.mem_write(out,b'\0'*4)
  u.mem_write(esp,struct.pack('<2I',self.end,out));u.reg_write(UC_X86_REG_ESP,esp);u.reg_write(UC_X86_REG_ECX,obj)
  try:
   u.emu_start(fields[field],self.end,count=30000)
   done=u.reg_read(UC_X86_REG_EIP)==self.end
   v=u.reg_read(UC_X86_REG_EAX) if field=='DataPointer' else self.rd(out)
   if v>=2**31:v-=2**32
   return dict(complete=done,value=v if done else None,return_code=(None if field=='DataPointer' else u.reg_read(UC_X86_REG_EAX)&255) if done else None,oob=self.oob)
  except Exception as e:return dict(complete=False,value=None,return_code=None,oob=self.oob,error=str(e))
def expected(raw,field):
 m=re.search(rb'(?m)^'+re.escape(field.encode())+rb'=([^\r\n\x00]*)',raw)
 return (atoi(m.group(1)),1) if m else (0,0)
rows=[];faults=[]
for ver in ['793-33937','796-44461']:
 root=ROOT/('SCANtest'+ver)/'inner'; n=Native(root/'TargetDir/Cam_Ajst.dll')
 for p in sorted(root.rglob('*')):
  if p.suffix.lower()!='.con':continue
  raw=p.read_bytes()
  for field in fields:
   r=n.run(raw,field); exp,ret=expected(raw,field); ok=r['complete'] and r['value']==exp and (field=='DataPointer' or r['return_code']==ret)
   rows.append(dict(version=ver,file=p.name,field=field,expected=exp,expected_present=ret,match=ok,**r))
 # Synthetic header with valid numerical data; every field under 17 variations
 variants=[b'0',b'1',b'2',b'8',b'-1',b'99999',b'  123',b'+42',b'23junk',b'junk23',b'',b'1.5',b'0x47',b'0001',b'  ',b'32768',b'2147483647']
 for field in fields:
  if field=='DataPointer':continue
  for val in variants:
   for delimiter in [b'\n',b'\r\n']:
    raw=b'[Oscilloscope]\nDataPointer=       100\n'+field.encode()+b'='+val+delimiter+b'END=0\n'
    r=n.run(raw,field);exp,ret=expected(raw,field)
    faults.append(dict(version=ver,field=field,variant=val.decode(),delimiter=repr(delimiter),expected=exp,expected_present=ret,match=r['complete'] and r['value']==exp and r['return_code']==ret,**r))
  for variant,raw in [('missing',b'[Oscilloscope]\n'),('unterminated',b'[Oscilloscope]\n'+field.encode()+b'=1'),('duplicate',field.encode()+b'=1\n'+field.encode()+b'=2\n'),('wrong_case',field.lower().encode()+b'=1\n')]:
   r=n.run(raw,field);exp,ret=expected(raw,field);faults.append(dict(version=ver,field=field,variant=variant,delimiter='',expected=exp,expected_present=ret,match=r['complete'] and r['value']==exp and r['return_code']==ret,**r))
 for variant,raw in [('normal',b'[Oscilloscope]\nDataPointer=       490\n'),('first_equals_wrong',b'Wrong=       123\nDataPointer=       490\n'),('no_equals',b'[Oscilloscope]\n'),('short',b'DataPointer=1\n'),('negative',b'DataPointer=        -1\n')]:
  r=n.run(raw,'DataPointer');exp,ret=expected(raw,'DataPointer');faults.append(dict(version=ver,field='DataPointer',variant=variant,delimiter='',expected=exp,expected_present=ret,match=r['complete'] and r['value']==exp,**r))
for name,rr in [('native_con_fields',rows),('native_con_mutations',faults)]:
 with (OUT/(name+'.csv')).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rr for k in r)));w.writeheader();w.writerows(rr)
 print(name,len(rr),'match',sum(r['match'] for r in rr),'completed',sum(r['complete'] for r in rr))
 print('mismatch groups',collections.Counter((r['field'],r.get('variant','original')) for r in rr if not r['match']))
