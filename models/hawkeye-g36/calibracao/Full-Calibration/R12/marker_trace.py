"""Execute isolated original SM 2.1 build 3185 marker search and decoder.
Input is simulated scanner gray bitmap, no hardware access. Stub only CRT/logging,
memory release and diagnostic UI. Stop before actual calibration/writes."""
from pathlib import Path
import argparse,hashlib,struct,json,math
import numpy as np,fitz,pefile
from unicorn import *
from unicorn.x86_const import *
from scipy.ndimage import gaussian_filter,rotate,shift
SHA='aa18b952b3f8cb5307de1ee82ab98610ad8e21bcb1a8f80802984aa39e4385cc'
AX,CX,DX,SP,PC=UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_EDX,UC_X86_REG_ESP,UC_X86_REG_EIP
O,STACK,IMG,STOP=0x800000,0x2f0000,0x1400000,0x300000
def run(exe,a):
 raw=Path(exe).read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 pe=pefile.PE(data=raw);u=Uc(UC_ARCH_X86,UC_MODE_32)
 for p,n in [(0,0x4000),(0x100000,0x220000),(0x400000,0xb0000),(0x700000,0x2900000)]:u.mem_map(p,n)
 u.mem_write(0x400000,pe.get_memory_mapped_image())
 w=lambda p,*v:u.mem_write(p,struct.pack('<'+'I'*len(v),*[x&0xffffffff for x in v]))
 r=lambda p:struct.unpack('<I',u.mem_read(p,4))[0]
 get=u.reg_read;set=u.reg_write;events=[];stubs=[];diagnostics=[];heap=0xc00000;errors=[]
 api={}
 for lib in pe.DIRECTORY_ENTRY_IMPORT:
  for imp in lib.imports:
   addr=STOP+0x1000+len(api)*16;api[addr]=imp.name.decode() if imp.name else str(imp.ordinal);w(imp.address,addr)
 def hook(u,p,size,d):
  nonlocal heap
  sp=get(SP);arg=lambda n:r(sp+n*4);ret=r(sp);name=api.get(p,'')
  # Known log calls and CRT only.
  v=0;pop=0
  if p==0x41da20:name='diagnostic_log'
  elif p==0x460fb6 or name=='free':name='free_simulated_buffer'
  elif name=='sprintf':
   u.mem_write(arg(1),b'\0')
  elif name=='malloc':
   v=heap;heap+=(arg(1)+31)&~15
  elif name=='memset':
   v=arg(1);u.mem_write(v,bytes([arg(2)&255])*arg(3))
  elif name in ('memcpy','memmove'):
   v=arg(1);u.mem_write(v,bytes(u.mem_read(arg(2),arg(3))))
  elif p==0x461490:
   name='ftol';sw=get(UC_X86_REG_FPSW);t=(sw>>11)&7;m,e=get(UC_X86_REG_FP0+t)
   v=int(math.ldexp(float(m)*(-1 if e>>15 else 1),(e&32767)-16383-63));set(DX,(v>>32)&0xffffffff);set(UC_X86_REG_FPSW,(sw&~0x3800)|(((t+1)%8)<<11))
  else:raise RuntimeError(('unhandled',hex(p),name,hex(ret)))
  stubs.append(name);set(AX,v&0xffffffff);set(SP,sp+4+pop);set(PC,ret)
 for p in (0x41da20,0x460fb6,0x461490):u.hook_add(UC_HOOK_CODE,hook,begin=p,end=p)
 u.hook_add(UC_HOOK_CODE,hook,begin=STOP+0x1000,end=STOP+0x5000)
 def bad(u,t,p,*args):errors.append((hex(p),hex(get(PC))));return False
 u.hook_add(UC_HOOK_MEM_INVALID,bad)
 def trace(u,p,size,d):
  events.append(hex(p))
  if p==0x422d56: diagnostics.append({'stage':'global_threshold','threshold':r(O+0x167c)})
  if p==0x4258e2: diagnostics.append({'stage':'finder_pair','x':get(UC_X86_REG_EBX),'y_first':r(get(SP)+0x34),'y_second':r(get(SP)+0x30)})
  if p==0x42591a: diagnostics.append({'stage':'thickness_return','al':get(AX)&255,'thickness':struct.unpack('<d',u.mem_read(get(SP)+0x60,8))[0]})
  if p==0x425939: diagnostics.append({'stage':'thickness_comparison','limit':r(get(SP)+0x58)})
  if p==0x42599a: diagnostics.append({'stage':'finder_found'})
  if p==0x4259cd: diagnostics.append({'stage':'corner_result','al':get(AX)&255})
  if p==0x425a0e: diagnostics.append({'stage':'decode_return','al':get(AX)&255})
  if p in (0x425ad3,0x425981,0x425983):u.emu_stop()
 for p in (0x422d56,0x4258e2,0x42591a,0x425939,0x4257ce,0x42599a,0x4259cd,0x4259f0,0x425a0e,0x425981,0x425983,0x425ad3,0x40dfa0):u.hook_add(UC_HOOK_CODE,trace,begin=p,end=p)
 set(UC_X86_REG_FPCW,0x37f);set(UC_X86_REG_FPTAG,65535);set(UC_X86_REG_FPSW,0)
 # Object initialization equivalent to constructor's default marker fields.
 # Decoder sets dynamic threshold itself at 0x40dc00.
 w(O+0x4f0+0xd24,100)
 h,width=a.shape;a=np.ascontiguousarray(a,dtype='u1');u.mem_write(IMG,a.tobytes()+bytes(200000))
 frame=STACK+0x1800;out=0x730000
 w(frame+8,out);w(O+0x14fc,a.size,a.size,IMG);w(O+0x1518,width,width,width,h,200,1)
 # Layout: +14fc allocation, +1500 length, +1504 image, +1508/+150c flags; +151c width, +1520 pitch, +1524 height, +152c dpi, +1530 format.
 w(O+0x151c,width,width,h,0,200,1)
 set(SP,STACK);set(UC_X86_REG_ESI,O);set(UC_X86_REG_EBP,frame)
 fault=None
 try:u.emu_start(0x425729,0x425ad3,count=120000000)
 except Exception as e:fault=str(e)
 result={'pc':hex(get(PC)),'class':r(out),'version':r(O+0x4f4),'flags':list(u.mem_read(O+0x4f8,4)),'ref':bytes(u.mem_read(O+0x4fc,20)).split(b'\0')[0].decode('ascii','replace'),'lab':list(struct.unpack('<6d',u.mem_read(O+0x560,48))),'events':events,'diagnostics':diagnostics,'fault':fault,'invalid':errors,'stubs':sorted(dict.fromkeys(stubs))}
 result['identified']=result['pc']=='0x425ad3' and result['version']==3 and result['flags']==[1]*4 and result['ref'].lower()=='it8data.it8' and result['lab']==[95,0,0,21,0,0]
 return result

def window(pdf,h=1600,dx=0):
 with fitz.open(pdf) as d:
  # Full nominal right 8-inch window of centered 36-inch field.
  p=d[0].get_pixmap(dpi=200,colorspace=fitz.csGRAY)
  arr=np.frombuffer(p.samples,'u1').reshape(p.height,p.width)
  right=round(990.6*200/25.4);left=right-1600
  return np.ascontiguousarray(arr[:h,left+dx:right+dx])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('exe');p.add_argument('pdf');p.add_argument('--height',type=int,default=1600);args=p.parse_args()
 print(json.dumps(run(args.exe,window(args.pdf,args.height)),indent=2))
