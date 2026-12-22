import sys,struct,glob,fitz,numpy as np,csv
sys.path.insert(0,'/tmp/emu')
from unicorn import *
from unicorn.x86_const import *
from scipy.ndimage import gaussian_filter
u=Uc(UC_ARCH_X86,UC_MODE_32)
o=0x100000;st=0x208000;end=0x300000;arr=0x110000;buf=0x120000;out=0x119000
for a,n in [(o,0x40000),(st-0x8000,0x10000),(end,4096),(0x400000,0xb0000)]:u.mem_map(a,n)
u.mem_write(0x400000,open('/tmp/orig/SM.exe','rb').read())
def w(a,*v):u.mem_write(a,struct.pack('<'+'I'*len(v),*[x&0xffffffff for x in v]))
def r(a):return int.from_bytes(u.mem_read(a,4),'little')
w(0x45547c,end+4);u.mem_write(end+4,b'\xc3')
import os
def ftol(u,pc,size,data):
 status=u.reg_read(UC_X86_REG_FPSW);t=(status>>11)&7
 mant,exp=u.reg_read(UC_X86_REG_FP0+t)
 value=int((-1 if exp>>15 else 1)*mant*2.**((exp&32767)-16383-63))
 u.reg_write(UC_X86_REG_FPSW,(status&~0x3800)|(((t+1)%8)<<11))
 u.reg_write(UC_X86_REG_EAX,value&0xffffffff);u.reg_write(UC_X86_REG_EDX,(value>>32)&0xffffffff)
w(0x455484,end+16);u.mem_write(end+16,b'\xc3')
u.hook_add(UC_HOOK_CODE,ftol,begin=end+16,end=end+16)
img=0x500000
u.mem_map(img,0x2000000)
def stub(u,a,n,data):
 sp=u.reg_read(UC_X86_REG_ESP)
 u.reg_write(UC_X86_REG_ESP,sp+4);u.reg_write(UC_X86_REG_EIP,r(sp))
for pc in [0x41aff0,0x425b00]:u.hook_add(UC_HOOK_CODE,stub,begin=pc,end=pc)
u.mem_protect(0x401000,0x54000,5)
def trace(u,a,size,unused):
 events.append(hex(a))
 if a==0x424111:u.emu_stop()
for a in [0x424111,0x423fc0,0x423ff7,0x424019,0x424863,0x424875]:
 u.hook_add(UC_HOOK_CODE,trace,begin=a,end=a)
def test(label,A):
 global events
 events=[]
 h,b=A.shape
 u.mem_write(o,bytes(0x4000));u.mem_write(st-0x1000,bytes(0x3000));u.mem_write(img,A.tobytes()+bytes(200000))
 w(st,end);u.reg_write(UC_X86_REG_ESP,st);u.reg_write(UC_X86_REG_ECX,o+0x4f0);u.emu_start(0x40c370,end,count=20000);assert u.reg_read(UC_X86_REG_EIP)==end
 ebp=st+0x1800
 w(ebp+8,out);w(out,0);w(o+0x14f8,A.size,A.size,img);w(o+0x1518,b,b,h);w(o+0x1528,200,1);w(o+0x1678,100)
 for reg,v in [(UC_X86_REG_ESP,st),(UC_X86_REG_ESI,o),(UC_X86_REG_EBP,ebp),(UC_X86_REG_FPCW,0x37f),(UC_X86_REG_FPTAG,65535),(UC_X86_REG_FPSW,0)]:u.reg_write(reg,v)
 u.ctl_flush_tb()
 try:u.emu_start(0x423da3,0x424877,count=200000000)
 finally:
  pc=u.reg_read(UC_X86_REG_EIP)
  print(label,h,r(out),r(o+0x1520),r(o+0x46d)&255,r(o+0x4b0)&65535,hex(pc),','.join(events),flush=True)
 assert pc in (0x424877,0x424111)
doc=fitz.open(glob.glob('output/HP815/*R20.pdf')[0])
pix=doc[0].get_pixmap(dpi=200,colorspace=fitz.csGRAY)
A=np.frombuffer(pix.samples,'u1').reshape(pix.height,pix.width)
for h in [3200,2600,1600]:
 for dx in [0,-160,160]:
  for kind in ['normal','blur','contraste','ruido','branco','inclinado','escala']:
   z=np.pad(A[:h],((0,0),(0,200)),constant_values=255)[:,6800+dx:8400+dx].copy()
   if kind=='blur':z=gaussian_filter(z,2)
   if kind=='contraste':z=(60+.52*z).astype('u1')
   if kind=='branco':z[:]=255
   if kind=='ruido':z=np.clip(z+np.random.default_rng(815).normal(0,9,z.shape),0,255).astype('u1')
   if kind=='inclinado':
    from scipy.ndimage import rotate
    z=rotate(z,.4,reshape=False,order=1,cval=255)
   if kind=='escala':z=z[:,np.clip(np.rint(np.arange(1600)*.997).astype(int),0,1599)]
   test(kind+'_'+str(dx),z)
   print(r(o+0x4f4),list(u.mem_read(o+0x4f8,4)),bytes(u.mem_read(o+0x4fc,12)),struct.unpack('<6d',u.mem_read(o+0x560,48)),flush=True)
   if r(o+0x4f4)!=2:print("wizard sem_identificacao");continue
   w(o+0x1c08,o);u.reg_write(UC_X86_REG_EBP,o);u.reg_write(UC_X86_REG_EAX,0);u.reg_write(UC_X86_REG_ESP,st)
   u.emu_start(0x43fe52,0x440185,count=200000)
   print('wizard',hex(u.reg_read(UC_X86_REG_EIP)),u.reg_read(UC_X86_REG_EAX)==o,flush=True)
