"""Execute only the x86 INI resolver function in Cam_Ajst.dll (Unicorn).
Win32 APIs and CRT strcpy_s are stubbed; no scanner device, no installer execution.
Usage: python emulate.py PATH_TO_EXTRACTED_ROOT OUTPUT_JSON
"""
from pathlib import Path
import sys, re, json, hashlib, struct
import pefile
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP, UC_X86_REG_EAX, UC_X86_REG_EIP
ROOT=Path(sys.argv[1]); OUT=Path(sys.argv[2])
def sections(text):
 d={}; sec=''
 for line in text.splitlines():
  line=line.strip()
  if line.startswith('[') and line.endswith(']'):
   sec=line[1:-1].lower(); d.setdefault(sec,{})
  elif '=' in line and not line.startswith((';','#')):
   k,v=line.split('=',1);d.setdefault(sec,{}).setdefault(k.strip().lower(),v.strip())
 return d
def run(f,ini,sec,key):
 p=pefile.PE(str(f)); image=p.get_memory_mapped_image(); base=p.OPTIONAL_HEADER.ImageBase
 u=Uc(UC_ARCH_X86,UC_MODE_32); u.mem_map(base,(len(image)+4095)&~4095);u.mem_write(base,image)
 stack=0x20000000; u.mem_map(stack,0x20000); out=0x20000800; fn=0x30000000;u.mem_map(fn,0x1000)
 stubs={}
 for i in p.DIRECTORY_ENTRY_IMPORT:
  for j in i.imports:
   if j.name in (b'GetModuleFileNameA',b'GetPrivateProfileStringA',b'strcpy_s'):
    a=fn+len(stubs)*16;stubs[a]=j.name.decode();u.mem_write(j.address,struct.pack('<I',a))
 end=fn+0x800
 def read32(a):return struct.unpack('<I',u.mem_read(a,4))[0]
 def s(a):
  r=bytearray()
  for i in range(4096):
   b=u.mem_read(a+i,1)[0]
   if not b:return r.decode('latin1')
   r.append(b)
  raise ValueError('unterminated')
 def put(a,v,n):b=v.encode('latin1')[:n-1];u.mem_write(a,b+b'\0');return len(b)
 trace=[]
 def hook(u,a,size,data):
  if a not in stubs:return
  esp=u.reg_read(UC_X86_REG_ESP)
  args=lambda n:[read32(esp+4+i*4) for i in range(n)]
  name=stubs[a]
  if name=='GetModuleFileNameA':
   _,dst,n=args(3); rv=put(dst,r'C:\Program Files\Contex\SCANtest\SCANtst6.exe',n);pop=12
  elif name=='strcpy_s':
   dst,n,src=args(3);put(dst,s(src),n);rv=0;pop=0
  else:
   section,k,default,dst,n,path=args(6);section=s(section);k=s(k);val=ini.get(section.lower(),{}).get(k.lower(),s(default));rv=put(dst,val,n);pop=24
   trace.append({'section':section,'key':k,'value':val,'path':s(path)})
  u.reg_write(UC_X86_REG_EAX,rv);u.reg_write(UC_X86_REG_ESP,esp+4+pop);u.reg_write(UC_X86_REG_EIP,read32(esp))
 u.hook_add(UC_HOOK_CODE,hook)
 secp=stack+0x100;keyp=stack+0x300;defp=stack+0x500
 for a,v in [(secp,sec),(keyp,key),(defp,'Not Found')]:put(a,v,256)
 esp=stack+0x1f000;u.mem_write(esp,struct.pack('<6I',end,secp,keyp,defp,out,260));u.reg_write(UC_X86_REG_ESP,esp)
 u.emu_start(0x1000b8b0,end,count=10000)
 assert u.reg_read(UC_X86_REG_EIP)==end,hex(u.reg_read(UC_X86_REG_EIP))
 return {'section':sec,'key':key,'value':s(out),'result':u.reg_read(UC_X86_REG_EAX)&255,'trace':trace}
out=[]
for v in ['793-33937','796-44461']:
 p=ROOT/('SCANtest'+v)/'inner'/'TargetDir'; ini=sections((p/'SCANtst6.ini').read_text(encoding='latin1'))
 f=p/'Cam_Ajst.dll'
 for sec in ['0x47','0x36','0x2E','HC68A','HC68A+','HAWK-EYE G36','HAWK-EYE G36+','Nova 36e','Nova 36e+','UNKNOWN_MODEL']:
  for key in ['OpticalAdjust_Ref','MTF_Limit','MTF_MaxDiff_Limit','USES DLL']:
   r=run(f,ini,sec,key);r['version']=v;out.append(r)
OUT.write_text(json.dumps(out,indent=2))
for r in out:
 if r['key']=='OpticalAdjust_Ref':print(r['version'],r['section'],r['value'],r['result'],[(x['section'],x['key']) for x in r['trace']])
print('Total:',len(out))
