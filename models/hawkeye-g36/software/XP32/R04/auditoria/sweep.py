"""Native x86 resolver stress tests. Stubs: Windows INI lookup, GetModuleFileNameA, strcpy_s.
Uses original DLLs; no hardware emulation or Windows execution."""
import sys, json, csv, struct, time, re, collections, hashlib
from pathlib import Path
import pefile
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import *
ROOT=Path(sys.argv[1]);OUT=Path(sys.argv[2]); OUT.mkdir(exist_ok=True,parents=True)
def sections(text):
 d={};sec=''
 for line in text.splitlines():
  line=line.strip()
  if line.startswith('[') and line.endswith(']'):sec=line[1:-1].lower();d.setdefault(sec,{})
  elif '=' in line and not line.startswith((';','#')):k,v=line.split('=',1);d.setdefault(sec,{}).setdefault(k.strip().lower(),v.strip())
 return d
class Harness:
 def __init__(self,f,ini):
  self.ini=ini; self.trace=[];self.p=pefile.PE(str(f)); im=self.p.get_memory_mapped_image(); base=self.p.OPTIONAL_HEADER.ImageBase
  u=self.u=Uc(UC_ARCH_X86,UC_MODE_32); u.mem_map(base,(len(im)+4095)&~4095);u.mem_write(base,im)
  self.stack=0x20000000;u.mem_map(self.stack,0x30000);self.out=self.stack+0x1000;fn=0x30000000;u.mem_map(fn,0x1000)
  self.stubs={}
  for i in self.p.DIRECTORY_ENTRY_IMPORT:
   for j in i.imports:
    if j.name in (b'GetModuleFileNameA',b'GetPrivateProfileStringA',b'strcpy_s'):
     a=fn+len(self.stubs)*16;self.stubs[a]=j.name.decode();u.mem_write(j.address,struct.pack('<I',a))
  self.end=fn+0x800
  u.hook_add(UC_HOOK_CODE,self.hook,begin=fn,end=fn+0x1000)
  self.context=u.context_save()
 def rd(self,a):return struct.unpack('<I',self.u.mem_read(a,4))[0]
 def s(self,a):
  # memory regions are large; read a bounded chunk without crossing page boundary
  chunks=[]
  for _ in range(16):
   n=min(256,4096-a%4096); b=bytes(self.u.mem_read(a,n));z=b.find(0)
   if z>=0:return (b''.join(chunks)+b[:z]).decode('latin1')
   chunks.append(b);a+=n
  raise ValueError('unterminated')
 def put(self,a,v,n):
  b=v.encode('latin1')[:n-1]; self.u.mem_write(a,b+b'\0');return len(b)
 def hook(self,u,a,size,data):
  if a not in self.stubs:return
  esp=u.reg_read(UC_X86_REG_ESP); args=lambda n:[self.rd(esp+4+i*4) for i in range(n)];name=self.stubs[a]
  if name=='GetModuleFileNameA':
   _,dst,n=args(3);rv=self.put(dst,self.path,n);pop=12
  elif name=='strcpy_s':
   dst,n,src=args(3);rv=0;self.put(dst,self.s(src),n);pop=0
  else:
   section,k,default,dst,n,path=args(6);section=self.s(section);k=self.s(k)
   val=self.ini.get(section.lower(),{}).get(k.lower(),self.s(default));rv=self.put(dst,val,n);pop=24
   self.trace.append((section,k,val))
  u.reg_write(UC_X86_REG_EAX,rv);u.reg_write(UC_X86_REG_ESP,esp+4+pop);u.reg_write(UC_X86_REG_EIP,self.rd(esp))
 def run(self,sec,key,default='Not Found',size=260,path=r'C:\Program Files\Contex\SCANtest\SCANtst6.exe'):
  u=self.u;u.context_restore(self.context);self.trace=[];self.path=path
  for off,v in [(0x100,sec),(0x500,key),(0x900,default)]:self.put(self.stack+off,v,512)
  u.mem_write(self.out,b'\0'*1024)
  esp=self.stack+0x2f000;u.mem_write(esp,struct.pack('<6I',self.end,self.stack+0x100,self.stack+0x500,self.stack+0x900,self.out,size));u.reg_write(UC_X86_REG_ESP,esp)
  try:
   u.emu_start(0x1000b8b0,self.end,count=15000)
   complete=u.reg_read(UC_X86_REG_EIP)==self.end
   return dict(value=self.s(self.out),result=u.reg_read(UC_X86_REG_EAX)&255 if complete else None,complete=complete,lookups=len(self.trace),trace=self.trace)
  except Exception as e:return dict(value='',result=None,complete=False,lookups=len(self.trace),error=str(e),trace=self.trace)
def oracle(ini,section,key,default='Not Found'):
 seen=set()
 while section.lower() not in seen:
  seen.add(section.lower());d=ini.get(section.lower(),{});a=d.get('alias',default)
  if a==default:
   v=d.get(key.lower(),default); return (v,int(v!=default))
  section=a
 return None
rows=[]; traces=[];summaries=[]
keys=['OpticalAdjust_Ref','MTF_Limit','MTF_MaxDiff_Limit','USES DLL','NoiseTest','Scanner']
for ver in ['793-33937','796-44461']:
 p=ROOT/('SCANtest'+ver)/'inner'/'TargetDir'; ini=sections((p/'SCANtst6.ini').read_text(encoding='latin1'));h=Harness(p/'Cam_Ajst.dll',ini)
 # 256 numeric codes as formatted in native reference loader; all original named sections; one unknown.
 cases=[('numeric',f'0x{i:X}') for i in range(256)]+[('named',s) for s in ini if not re.fullmatch(r'0x[0-9a-f]+',s)]+[('unknown','__unknown__')]
 n0=len(rows)
 for group,section in cases:
  for key in keys:
   r=h.run(section,key); expected=oracle(ini,section,key)
   ok=expected is not None and r['complete'] and (r['value'],r['result'])==expected
   row=dict(version=ver,group=group,section=section,key=key,value=r['value'],return_code=r['result'],complete=r['complete'],lookups=r['lookups'],oracle_match=ok)
   rows.append(row)
   if not ok or section.lower() in ('0x47','0x36','hc68a','hawk-eye g36','__unknown__'):traces.append(dict(row,trace=r['trace'],expected=expected,error=r.get('error')))
 print(ver,'cases',len(rows)-n0,'matches',sum(r['oracle_match'] for r in rows[n0:]),'stopped',sum(not r['complete'] for r in rows[n0:]),flush=True)
 # Inject synthetic config faults in memory only, not OEM file. Test alias chains and cycles.
 scenarios={
 'single':{'a':{'opticaladjust_ref':'test.CON'}},
 'multi':{'a':{'alias':'b'},'b':{'alias':'c'},'c':{'opticaladjust_ref':'test.CON'}},
 'missing_target':{'a':{'alias':'b'}},
 'cycle_self':{'a':{'alias':'a'}},
 'cycle_two':{'a':{'alias':'b'},'b':{'alias':'a'}},
 'cycle_three':{'a':{'alias':'b'},'b':{'alias':'c'},'c':{'alias':'a'}},
 'case_folded':{'a':{'alias':'B'},'b':{'opticaladjust_ref':'test.CON'}},
 'chain_32':{**{('a' if i==0 else f'a{i}'):{'alias':f'a{i+1}'} for i in range(32)},'a32':{'opticaladjust_ref':'test.CON'}}
 }
 for name,isec in scenarios.items():
  h.ini=isec;r=h.run('a','OpticalAdjust_Ref');exp=oracle(isec,'a','OpticalAdjust_Ref')
  summaries.append(dict(version=ver,scenario=name,complete=r['complete'],value=r['value'],return_code=r['result'],lookups=r['lookups'],expected=exp,trace=r['trace'][:40]))
 h.ini=ini
 for count in [8,16,32,64,128,260]:
  r=h.run('0x47','OpticalAdjust_Ref',size=count);summaries.append(dict(version=ver,scenario=f'buffer_{count}',complete=r['complete'],value=r['value'],return_code=r['result'],lookups=r['lookups'],trace=r['trace'][:10]))
with (OUT/'resolver_sweep.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
(OUT/'resolver_traces.json').write_text(json.dumps(traces,indent=2))
(OUT/'fault_scenarios.json').write_text(json.dumps(summaries,indent=2))
print('total',len(rows),'matched',sum(r['oracle_match'] for r in rows),'faults',len(summaries))
