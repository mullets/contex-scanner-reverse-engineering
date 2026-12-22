import sys,struct,fitz,glob,numpy as np
sys.path.insert(0,'/tmp/emu')
from unicorn import *
from unicorn.x86_const import *
from scipy.ndimage import gaussian_filter
u=Uc(UC_ARCH_X86,UC_MODE_32)
base=0x111e0000;obj=0x100000;buf=0x400000;sp=0x202000;stop=0x300000
for a,n in [(base,0x30000),(obj,0x6000),(sp-8192,12288),(stop,4096),(buf,0x800000)]:u.mem_map(a,n)
u.mem_write(base,open('/tmp/sc/Stitch.dll','rb').read())
def w(a,*vs):u.mem_write(a,struct.pack('<'+'I'*len(vs),*vs))
def r(a):return int.from_bytes(u.mem_read(a,4),'little')
def call(off,*args,fp=False):
 w(sp,stop,*args)
 u.reg_write(UC_X86_REG_ESP,sp);u.reg_write(UC_X86_REG_ECX,obj)
 u.reg_write(UC_X86_REG_FPTAG,65535);u.reg_write(UC_X86_REG_FPCW,0x37f)
 u.emu_start(base+off,stop,count=15000000)
 assert u.reg_read(UC_X86_REG_EIP)==stop
 if fp:
  mant,exp=u.reg_read(UC_X86_REG_ST0) if False else u.reg_read(UC_X86_REG_FP0+((u.reg_read(UC_X86_REG_FPSW)>>11)&7))
  return (-1 if exp>>15 else 1)*mant*2.**((exp&32767)-16383-63)
 return u.reg_read(UC_X86_REG_EAX)
def service(uc,pc,size,data):
 s=uc.reg_read(UC_X86_REG_ESP)
 uc.reg_write(UC_X86_REG_EAX,gen if pc==stop+16 else 0)
 uc.reg_write(UC_X86_REG_ESP,s+4+(4 if pc==base+0xbf50 else 0))
 uc.reg_write(UC_X86_REG_EIP,r(s))
for addr in [stop+16,stop+32,base+0x9aa0,base+0xbf50]:u.hook_add(UC_HOOK_CODE,service,begin=addr,end=addr)
w(base+0x182fc,stop+32);w(obj+0x288,obj+0x3000);w(obj+0x3004,stop+16)
doc=fitz.open(glob.glob('output/HP815/*Contex_R20.pdf')[0]);p=doc[0]
def run(a,d):
 h,b=a.shape
 u.mem_write(buf,a.tobytes());w(obj+4,a.size,buf,b//2,b-b//2);w(obj+32,b,0,h,0,d,1)
 call(0x5310)
 gate=call(0x7160)&255
 aa=[call(0x5380,0,i,0,fp=True) for i in [0,1]]
 return [r(obj+0x1134),gate,r(obj+0xa84),r(obj+0xa88),*aa]
def raster(d,y,h):
 im=p.get_pixmap(matrix=fitz.Matrix(d/72,d/72),clip=fitz.Rect(*[v*72/25.4 for v in [482.6,y*25.4,584.2,(y+h)*25.4]]),colorspace=fitz.csGRAY)
 return np.frombuffer(im.samples,np.uint8).reshape(im.height,im.width).copy()
if __name__=='__main__':
 for d in [200,300,400,600]:
  g=raster(d,4.2,4);print(d,run(g,d),flush=True)
  g[round(30*d/25.4):round(36*d/25.4),:]=255
  print('blank line',run(g,d),flush=True)
