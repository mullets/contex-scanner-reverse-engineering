from pathlib import Path
import hashlib,struct,sys,csv
import fitz, numpy as np
from scipy.ndimage import gaussian_filter
from unicorn import *
from unicorn.x86_const import *
raw=Path('Stitch.dll').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='cd218d259949e719b5890453a7257cba89790dad6d49d961a9189fb1748b636d'
base,obj,buf,sp,stop=0x111e0000,0x100000,0x400000,0x202000,0x300000
dlg=obj+0x5000
def simulate(d,frames,dx=0,dy=0,feedback=False,limit=1000,render=None):
 u=Uc(UC_ARCH_X86,UC_MODE_32)
 for a,n in [(0,4096),(base,0x30000),(obj,0x6000),(sp-8192,12288),(stop,4096),(buf,0x800000)]:u.mem_map(a,n)
 u.mem_write(base,raw);u.mem_protect(base+4096,0x17000,5)
 def w(a,*vs):u.mem_write(a,struct.pack('<'+'I'*len(vs),*[v&0xffffffff for v in vs]))
 def r(a):return int.from_bytes(u.mem_read(a,4),'little')
 def si(a):return int.from_bytes(u.mem_read(a,4),'little',signed=True)
 def val(a):return round(struct.unpack('<d',u.mem_read(a,8))[0],6)
 w(dlg+0xd8,obj);w(obj+0x288,obj+0x3000);w(obj+0x3000,stop+64,stop+16)
 w(obj+0x458,obj+0x3500);u.mem_write(obj+0x3508,struct.pack('>I',d))
 w(base+0x1b41c,-1)
 w(base+0x182fc,stop+32);w(base+0x1805c,stop+48);w(base+0x18358,stop+80);w(base+0x18378,stop+96)
 # Interface Windows e equipamento emulado
 hooks={0x168ce:0,0x16700:0,0x16a50:0,0x168d4:4,0x16880:4,0x16886:4,0x1688c:4,0x16838:0,0x16832:0,0x14500:0,0x30c0:0,0xe310:0,0x2970:0,0x1687a:4,0x16706:12,0x9aa0:0,0xbf50:4,0xbcd0:0,0xc9a0:4,0xc290:0,0x16892:24,0x42f0:4,0xbc70:0,0xc230:12}
 log=[];caps=[];sends=[];state=[dx,dy];steps=[];times=[]
 def emu(u,p,n,off):
  s=u.reg_read(UC_X86_REG_ESP);ret=r(s);v=0
  if off==0x168ce:v=obj+0x4000
  if off==0x16a50:
   status=u.reg_read(UC_X86_REG_FPSW);t=(status>>11)&7
   mant,exp=u.reg_read(UC_X86_REG_FP0+t)
   v=int((-1 if exp>>15 else 1)*mant*2.**((exp&32767)-16383-63)) if mant else 0
   u.reg_write(UC_X86_REG_FPSW,(status&~0x3800)|(((t+1)%8)<<11))
  if off==0xbcd0:v=1
  if off==0x16892:
   assert r(s+4)==base+0x1b60
   w(s+20,stop+128,r(s+8));u.reg_write(UC_X86_REG_ESP,s+20);u.reg_write(UC_X86_REG_EIP,base+0x1b60)
   times.append(ret);return
  if off==0x42f0:
   second=r(obj+0x4a8)&255
   z=frames[second].copy()
   h,b=z.shape
   a=b//2
   pad=max(6,*map(abs,state))
   assert pad<=128
   if render is not None:z=render(second,*state)
   else:z[:,a:]=np.pad(z,((pad,pad),(pad,pad)),mode="edge")[pad-state[1]:pad-state[1]+h,pad+a-state[0]:pad+b-state[0]]
   caps.append([second,*state])
   u.mem_write(buf,z.tobytes());w(obj+4,z.size,buf,a,b-a);w(obj+32,b,0,h,0,d,1)
   u.reg_write(UC_X86_REG_ECX,obj)
   w(s,stop+144);times.append(ret);u.reg_write(UC_X86_REG_EIP,base+0x5310);return
  if p==stop+128:ret=times.pop();v=1
  if p==stop+144:ret=times.pop();v=1
  if p==stop+16:v=6
  if p==stop+64:v=2
  if p==stop+96:
   if r(s+12)==24:
    assert r(s+16)==255 and r(s+20)==1
    u.mem_write(r(s+8),struct.pack(">6i",*([-limit,limit]*3)));w(r(s+24),24)
   else:
    assert r(s+12)==21
    u.mem_write(r(s+8),bytes([0,48])+bytes(19));w(r(s+24),21)
  if p==stop+80:
   assert r(s+24)==3
   sends.append([*struct.unpack('3b',u.mem_read(r(s+8),3)),si(obj+0xab8),si(obj+0xac4)])
   if feedback==1 and (len(sends)%2)==1:
    state[0]-=sends[-1][3]-1;state[1]+=round(val(obj+0xb88))
   if feedback==2:
    if len(sends)%2:state[1]+=round(val(obj+0xb88))
    else:state[0]-=sends[-1][4]
  u.reg_write(UC_X86_REG_EAX,v&0xffffffff)
  u.reg_write(UC_X86_REG_ESP,s+4+hooks.get(off,4 if p==stop+48 else 0));u.reg_write(UC_X86_REG_EIP,ret)
 for x in list(hooks)+[stop+v-base for v in (16,32,48,64,80,96,128,144)]:
  u.hook_add(UC_HOOK_CODE,emu,x,begin=base+x,end=base+x)
 def watch(u,p,n,x):
  log.append(hex(x))
  if x in (0x1aa8,0x1ace,0x1aee,0x1b3b,0x1b4f,0x6b1c,0x606e,0x1d0a,0x1b34,0x187d):
   s=u.reg_read(UC_X86_REG_ESP)
   steps.append([hex(x),r(obj+0xb28),r(obj+0xb80),val(obj+0xb88),si(obj+0xab8),si(obj+0xac4),val(s+0x18),r(s+0x14)&255])
   u.emu_stop()
 for x in (0x1aa8,0x1ace,0x1aee,0x1b3b,0x1b4f,0x6b1c,0x606e,0x1d0a,0x1b34,0x187d,0x765d,0x7160,0x1cdd,0x1cc9,0x5e00,0x1bf0,0x1b60,0x5310):
  u.hook_add(UC_HOOK_CODE,watch,x,begin=base+x,end=base+x)
 for j in range(3):
  for reg,v in [(UC_X86_REG_ESP,sp),(UC_X86_REG_ECX,dlg),(UC_X86_REG_FPCW,0x37f),(UC_X86_REG_FPTAG,65535),(UC_X86_REG_FPSW,0)]:u.reg_write(reg,v)
  w(sp,stop)
  try:u.emu_start(base+0x1810,stop,count=50000000)
  except Exception:
   print(hex(u.reg_read(UC_X86_REG_EIP)),log,caps,sends,times);raise
  assert len(steps)>j,(hex(u.reg_read(UC_X86_REG_EIP)),caps,log,sends)
  if steps[-1][0]!='0x1aa8':break
  w(obj+8,0)
 assert bytes(u.mem_read(base+4096,0x17000))==raw[4096:0x18000]
 return steps,caps,sends,log
def raster(doc,d,y,h):
 p=doc[0]
 x=p.rect.width*25.4/144
 mat=fitz.Matrix(d/72,d/72)
 g=p.get_pixmap(matrix=mat,clip=fitz.Rect(*[v*72/25.4 for v in [x-50.8,y*25.4,x+50.8,(y+h)*25.4]]),colorspace=fitz.csGRAY)
 a=np.full((round(d*h),d*4),255,'u1')
 if g.height:
  b=np.frombuffer(g.samples,np.uint8).reshape(g.height,g.width)
  a[:len(b),:]=b[:len(a),:d*4]
 return a
def pair(doc,d):return [raster(doc,d,4.2,4),raster(doc,d,19.5,2.5)]
if __name__=='__main__':
 a=pair(fitz.open('CAMP_HP815_4200_Contex_R20.pdf'),400)
 for x,y in [(0,0),(2,0),(0,2),(2,2)]:print(simulate(400,a,x,y))
