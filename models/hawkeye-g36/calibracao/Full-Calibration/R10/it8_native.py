"""Original SM 3185 IT8 detector and sampler, x86 emulation; synthetic input only."""
from pathlib import Path
import argparse,hashlib,struct,json,math
import numpy as np,fitz,pefile
from unicorn import *
from unicorn.x86_const import *
from scipy.ndimage import gaussian_filter,rotate,shift
SHA='aa18b952b3f8cb5307de1ee82ab98610ad8e21bcb1a8f80802984aa39e4385cc'
AX,CX,DX,SP,PC=UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_EDX,UC_X86_REG_ESP,UC_X86_REG_EIP
O,STACK,IMG,STOP=0x800000,0x2f0000,0x1400000,0x300000
def run(exe,a,dpi=200):
 raw=Path(exe).read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 pe=pefile.PE(data=raw);u=Uc(UC_ARCH_X86,UC_MODE_32)
 for p,n in [(0,0x4000),(0x100000,0x220000),(0x400000,0xb0000),(0x700000,0x2900000)]:u.mem_map(p,n)
 u.mem_write(0x400000,pe.get_memory_mapped_image())
 w=lambda p,*v:u.mem_write(p,struct.pack('<'+'I'*len(v),*[x&0xffffffff for x in v]))
 r=lambda p:struct.unpack('<I',u.mem_read(p,4))[0]
 get=u.reg_read;set=u.reg_write;events=[];stubs=[];heap=0xc00000;errors=[]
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
  elif p in (0x460fb6,0x460fc2) or name=='free':name='free_simulated_buffer'
  elif name=='sprintf':
   u.mem_write(arg(1),b'\0')
  elif p in (0x460fbc,0x460fce) or name=='malloc':
   name='malloc'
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
 for p in (0x41da20,0x460fb6,0x460fc2,0x460fbc,0x460fce,0x461490):u.hook_add(UC_HOOK_CODE,hook,begin=p,end=p)
 u.hook_add(UC_HOOK_CODE,hook,begin=STOP+0x1000,end=STOP+0x5000)
 def bad(u,t,p,*args):errors.append((hex(p),hex(get(PC))));return False
 u.hook_add(UC_HOOK_MEM_INVALID,bad)
 set(UC_X86_REG_FPCW,0x37f);set(UC_X86_REG_FPTAG,65535);set(UC_X86_REG_FPSW,0)
 target=O;pic=O+0x6000
 h,width,c=a.shape;a=np.ascontiguousarray(a,dtype='u1');u.mem_write(IMG,a.tobytes()+bytes(200000))
 w(pic,a.size,a.size,IMG);w(pic+0x20,width,width*3,h);w(pic+0x30,dpi,2)
 def call(addr):
  w(STACK,STOP);set(SP,STACK);set(CX,target)
  u.emu_start(addr,STOP,count=250000000)
  assert get(PC)==STOP,hex(get(PC))
  return get(AX)&255
 fault=None;ok=False
 try:
  call(0x4103f0);w(target+0x8c,pic)
  ok=bool(call(0x412e20))
 except Exception as e:fault=str(e)
 corners=list(struct.unpack('<16i',u.mem_read(target+0x94,64)))
 vals=np.frombuffer(u.mem_read(r(target+0x100),0x2400),'<f8').reshape(16,24,3) if r(target+0x100) else np.zeros((16,24,3))
 xy=np.frombuffer(u.mem_read(target+0x10c,16*24*8),'<i4').reshape(16,24,2)
 indices=[(r,c) for r in range(1,13) for c in range(1,23)]+[(14,c) for c in range(24)]
 patch=vals[tuple(np.array(indices).T)]
 return dict(patches=patch.tolist(),positions=[xy[r,c].tolist() for r,c in indices],ok=ok,pc=hex(get(PC)),fault=fault,invalid=errors,corners=corners,stubs=sorted(dict.fromkeys(stubs)),nonzero=int(np.count_nonzero(vals)),sample=vals[:2,:4].tolist())

def window(pdf,width_mm=254,dpi=200,xoff=0,yoff=0):
 with fitz.open(pdf) as d:
  p=d[0].get_pixmap(dpi=dpi,clip=fitz.Rect((76.2+xoff)*72/25.4,yoff*72/25.4,(76.2+xoff+width_mm)*72/25.4,(yoff+177.8)*72/25.4),colorspace=fitz.csRGB)
  return np.frombuffer(p.samples,'u1').reshape(p.height,p.width,3)
if __name__=='__main__':
 import sys
 a=window(sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 254)
 if len(sys.argv)>4:a=(255*(a.astype(float)/255)**float(sys.argv[4])).astype('u1')
 print(json.dumps(run(sys.argv[1],a),indent=2))
