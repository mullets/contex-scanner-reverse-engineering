"""Native 32-bit x86 MTF wrapper emulation. No hardware or firmware interface."""
import csv,sys,struct,re,json
from pathlib import Path
import numpy as np,pefile
from unicorn import *
from unicorn.x86_const import *
from scipy.ndimage import gaussian_filter1d,shift
def load(p):
 b=p.read_bytes();o=int(re.search(rb'DataPointer=\s*(\d+)',b).group(1));return np.frombuffer(b[o:],np.uint8).reshape(-1,3).copy()
class MTF:
 def __init__(self,dll,ver):
  self.ver=ver;self.u=u=Uc(UC_ARCH_X86,UC_MODE_32);p=pefile.PE(str(dll));im=p.get_memory_mapped_image();u.mem_map(0x10000000,(len(im)+4095)&~4095);u.mem_write(0x10000000,im);u.mem_map(0x20000000,0x200000);u.mem_map(0x30000000,0x1000)
  self.o=0x20001000;self.meta=0x20002000;self.src=0x20010000;self.raw=[0x20030010+i*0x10000 for i in range(3)];self.maps=[0x20070000+i*0x10000 for i in range(6)];self.sp=0x201f0000;self.end=0x30000000;self.stub=0x30000100
  self.wrap=0x10019010-(0x10 if ver=='793' else 0)
  # Resolve the memset jump thunk from original first call in RGB modulation function.
  rgb=0x18a80-(0x10 if ver=='793' else 0);loc=rgb+0x7c;assert im[loc]==0xe8
  target=loc+5+struct.unpack_from('<i',im,loc+1)[0];assert im[target:target+2]==b'\xff\x25'
  iat=struct.unpack_from('<I',im,target+2)[0];u.mem_write(iat,struct.pack('<I',self.stub))
  u.hook_add(UC_HOOK_CODE,self.memset,begin=self.stub,end=self.stub)
  self.ctx=u.context_save()
 def memset(self,u,a,s,v):
  sp=u.reg_read(UC_X86_REG_ESP);ret,d,val,n=struct.unpack('<4I',u.mem_read(sp,16));assert n<=30000;u.mem_write(d,bytes([val&255])*n);u.reg_write(UC_X86_REG_EAX,d);u.reg_write(UC_X86_REG_ESP,sp+4);u.reg_write(UC_X86_REG_EIP,ret)
 def go(self,a,ref,roi=None,white=255,black=0,factor=(1.,1.,1.),counts=None,limit=20):
  u=self.u;u.context_restore(self.ctx);n=len(a);assert n==len(ref);counts=counts or [n];assert sum(counts)==n
  for addr in [self.o,self.meta]:u.mem_write(addr,b'\0'*0x200)
  def put(addr,v):u.mem_write(addr,struct.pack('<i',v))
  for i,addr in enumerate(self.raw):
   u.mem_write(addr-2,bytes([int(a[0,i])])*2+a[:,i].tobytes()+bytes([int(a[-1,i])])*3);put(self.o+4*i,addr)
  u.mem_write(self.src,ref.tobytes()+bytes(ref[-1]));put(self.meta+0x10,self.src);
  for i,c in enumerate(counts):put(self.meta+0x14+4*i,c*3)
  put(self.meta+0x38,n);put(self.meta+0x48,0);put(self.meta+0x4c,2);put(self.meta+0xc,1)
  put(self.o+0x10,len(counts));put(self.o+0x14,self.meta);u.mem_write(self.o+0x20,struct.pack('<3d',*factor))
  for i,addr in enumerate(self.maps):u.mem_write(addr,b'\0'*n);put(self.o+0x38+4*i,addr)
  put(self.o+0xa8,17);put(self.o+0xf8,limit);put(self.o+0xf0,white);put(self.o+0xf4,black)
  
  for i in range(len(counts)):put(self.o+0xb0+4*i,roi[0] if roi else -1);put(self.o+0xd0+4*i,roi[1] if roi else -1)
  u.mem_write(self.sp,struct.pack('<I',self.end));u.reg_write(UC_X86_REG_ESP,self.sp);u.reg_write(UC_X86_REG_ECX,self.o)
  u.emu_start(self.wrap,self.end,count=2_000_000_000);assert u.reg_read(UC_X86_REG_EIP)==self.end,('emulation budget',hex(u.reg_read(UC_X86_REG_EIP)))
  x=np.array([np.frombuffer(u.mem_read(addr,n),np.uint8) for addr in self.maps]);read=lambda z:struct.unpack('<i',u.mem_read(self.o+z,4))[0]
  return x,dict(wrapper_AL=u.reg_read(UC_X86_REG_EAX)&255,start=read(0xb0),end=read(0xd0),min_rgb=read(0x68),max_dev=read(0x88),accepted=int(np.all(x[5]==1)),positive_rgb=int(np.count_nonzero(np.all(x[:3]>0,axis=0))),active_maps=int(np.count_nonzero(np.any(x[:3]>0,axis=0))),per_camera=[dict(start=read(0xb0+4*i),end=read(0xd0+4*i),min_rgb=read(0x68+4*i),max_dev=read(0x88+4*i),accepted=int(np.all(x[5,sum(counts[:i]):sum(counts[:i+1])]==1))) for i in range(len(counts))])
def main():
 root=Path(sys.argv[1]);out=Path(sys.argv[2]);lab=Path(sys.argv[3]);a=load(lab/'LAB_G02_N7500.con');n=len(a)
 xx=500+(np.arange(n)+.5-n/2)*.127
 roi=lambda lo,hi:(int(np.searchsorted(xx,lo)),int(np.searchsorted(xx,hi)))
 rois={'native_auto':None,'C1':roi(155,285),'C2':roi(435,565),'C3':roi(715,845)}
 rng=np.random.default_rng(20261223)
 scenarios={'G02_exact':a,'G02_blur_0.5px':gaussian_filter1d(a.astype(float),.5,axis=0).round().astype(np.uint8),'G02_blur_1px':gaussian_filter1d(a.astype(float),1,axis=0).round().astype(np.uint8),'G02_blur_2px':gaussian_filter1d(a.astype(float),2,axis=0).round().astype(np.uint8),'G02_noise_1DN':np.clip(a.astype(float)+rng.normal(0,1,a.shape),0,255).round().astype(np.uint8),'flat_control':np.full_like(a,100),'sine_control':np.repeat((100+80*np.sin(2*np.pi*np.arange(n)/6.7)).round().astype(np.uint8)[:,None],3,axis=1),'RGB_imbalance':np.stack([(100+amp*np.sin(2*np.pi*np.arange(n)/6.7)).round().astype(np.uint8) for amp in (80,80,25)],axis=1),'OEM25_resampled':load(lab/'LAB_G6C1W25_RESAMPLED_N7500.con')}
 rows=[];maps={}
 for ver in ['793','796']:
  native=MTF(next(root.glob('SCANtest'+ver+'-*'))/'inner/TargetDir/Cam_Ajst.dll',ver)
  for name,v in scenarios.items():
   for r,window in rois.items():
    for white,black in [(255,0),(180,10)]:
     x,z=native.go(v,a,window,white,black)
     row=dict(version=ver,scenario=name,roi=r,white=white,black=black,**z)
     rows.append(row);maps[f'{ver}_{name}_{r}_{white}']=x[:3] 
     if white==255: print(row,flush=True)
 with (out/'qa'/'mtf_native.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 np.savez_compressed(out/'qa'/'mtf_maps.npz',**maps)
if __name__=='__main__':main()
