from pathlib import Path
import hashlib,struct
import fitz, numpy as np
from unicorn import *
from unicorn.x86_const import *
raw=Path('Stitch.dll').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='cd218d259949e719b5890453a7257cba89790dad6d49d961a9189fb1748b636d'
base,obj,buf,sp,stop=0x111e0000,0x100000,0x400000,0x202000,0x300000
dlg=obj+0x5000
def simulate(d,frames,*,limit=4,render,ganho=.00005,feedback=True,sem_vertical=False):
 u=Uc(UC_ARCH_X86,UC_MODE_32)
 for a,n in [(0,4096),(base,0x30000),(obj,0x6000),(sp-8192,12288),(stop,4096),(buf,0x800000)]:u.mem_map(a,n)
 u.mem_write(base,raw);u.mem_protect(base+4096,0x17000,5)
 def w(a,*vs):u.mem_write(a,struct.pack('<'+'I'*len(vs),*[v&0xffffffff for v in vs]))
 def r(a):return int.from_bytes(u.mem_read(a,4),'little')
 def si(a):return int.from_bytes(u.mem_read(a,4),'little',signed=True)
 def val(a):return round(struct.unpack('<d',u.mem_read(a,8))[0],6)
 w(dlg+0xd8,obj);w(obj+0x288,obj+0x3000);w(obj+0x3000,stop+64,stop+16,0,0,stop+32)
 w(obj+0x458,obj+0x3500);u.mem_write(obj+0x3508,struct.pack('>I',d))
 w(base+0x1b41c,-1)
 w(obj+0x450,obj+0x3600);u.mem_write(obj+0x3603,b'\x50')
 u.mem_write(obj+0xa68,struct.pack('<2d',.2,.1))
 for n in range(3): w(obj+0xb88+8*n,0xe0000000,0x4168f893)
 assert struct.unpack_from('<4d',raw,0x18780)==(.75,-.75,-1.,1.)
 w(base+0x18370,stop+160);w(base+0x1835c,stop+176)
 pulsos=[];medidas=[]
 w(base+0x182fc,stop+32);w(base+0x1805c,stop+48);w(base+0x18358,stop+80);w(base+0x18378,stop+96)
 # Interface Windows e equipamento emulado
 hooks={0x1689e:0,0x99a0:0,0x168ce:0,0x16700:0,0x16a50:0,0x168d4:4,0x16880:4,0x16886:4,0x1688c:4,0x16838:0,0x16832:0,0x14500:0,0x30c0:0,0xe310:0,0x2970:0,0x1687a:4,0x16706:12,0x9aa0:0,0xbf50:4,0xbcd0:0,0xc9a0:4,0xc290:0,0x16892:24,0x42f0:4,0xbc70:0}
 log=[];caps=[];sends=[];state=[0,0];steps=[];times=[];porta=[];leituras=[]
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
   assert r(s+4) in (base+0x1b60,base+0x2890)
   w(s+20,stop+128,r(s+8));u.reg_write(UC_X86_REG_ESP,s+20);u.reg_write(UC_X86_REG_EIP,r(s+4))
   times.append(ret);return
  if off==0x42f0:
   second=r(obj+0x4a8)&255
   z=render(second,*state)
   assert z.shape==frames[second].shape
   h,b=z.shape
   a=b//2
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
  if p==stop+176:
   assert (r(s+12),r(s+16),r(s+20),r(s+24))==(1,1,0,5)
   leituras.append(sends[-1][:3] if sends else [0,0,0])
   u.mem_write(r(s+8),struct.pack('3b',*leituras[-1])+b'\0\0')
  if p==stop+160:
   assert (r(s+12),r(s+16),r(s+20))==(5,248,0)
   ch,pulse=struct.unpack('>Bi',u.mem_read(r(s+8),5))
   pulsos.append([r(base+0x1c400),ch,pulse])
   state[1]-=pulse*ganho*d/25400
  if p==stop+80:
   assert (r(s+12),r(s+16),r(s+20),r(s+24))==(1,1,0,3)
   sends.append([*struct.unpack('3b',u.mem_read(r(s+8),3)),si(obj+0xab8),si(obj+0xac4)])
   if feedback:state[0]=-sends[-1][0]
  u.reg_write(UC_X86_REG_EAX,v&0xffffffff)
  u.reg_write(UC_X86_REG_ESP,s+4+hooks.get(off,4 if p==stop+48 else 0));u.reg_write(UC_X86_REG_EIP,ret)
 for x in list(hooks)+[stop+v-base for v in (16,32,48,64,80,96,128,144,160,176)]:
  u.hook_add(UC_HOOK_CODE,emu,x,begin=base+x,end=base+x)
 def watch(u,p,n,x):
  log.append(hex(x))
  if x==0x7550:porta.append(val(obj+0xb88))
  if x in (0x1f73,0x216e,0x22da):
   medidas.append([len(pulsos),round(state[1],6),val(obj+0xb88)])
  if x in (0x2579,0x2556,0x252d,0x24cb,0x22fc,0x2477):
   u.emu_stop()
  if x in (0x1aa8,0x1ace,0x1aee,0x1b3b,0x1b4f,0x6b1c,0x606e,0x1d0a,0x1b34,0x187d):
   s=u.reg_read(UC_X86_REG_ESP)
   steps.append([hex(x),r(obj+0xb28),r(obj+0xb80),val(obj+0xb88),si(obj+0xab8),si(obj+0xac4),val(s+0x18),r(s+0x14)&255])
   u.emu_stop()
 for x in (0x1aa8,0x1ace,0x1aee,0x1b3b,0x1b4f,0x6b1c,0x606e,0x1d0a,0x1b34,0x187d,0x765d,0x7160,0x1cdd,0x1cc9,0x5e00,0x1bf0,0x1b60,0x5310,0x7550,0x18a4,0x1f73,0x216e,0x22da,0x2579,0x2564,0x2556,0x252d,0x24cb,0x22fc,0x2477):
  u.hook_add(UC_HOOK_CODE,watch,x,begin=base+x,end=base+x)
 vertical=not sem_vertical
 v=None
 for j in range(-1 if vertical else 0,3):
  for reg,val_r in [(UC_X86_REG_ESP,sp),(UC_X86_REG_ECX,dlg),(UC_X86_REG_FPCW,0x37f),(UC_X86_REG_FPTAG,65535),(UC_X86_REG_FPSW,0)]:u.reg_write(reg,val_r)
  w(sp,stop)
  try:u.emu_start(base+(0x1e50 if vertical else 0x1810),stop,count=200000000)
  except Exception:
   print(hex(u.reg_read(UC_X86_REG_EIP)),log,caps,sends,times,medidas,pulsos,[hex(r(u.reg_read(UC_X86_REG_ESP)+4*n)) for n in range(10)]);raise
  if vertical:
   pc=u.reg_read(UC_X86_REG_EIP)-base
   if pc==0x2579 and '0x2564' in log:pc=0x2564
   assert pc in (0x1d0a,0x2564,0x2556,0x252d,0x24cb,0x22fc,0x2477),(hex(pc),log,pulsos,medidas)
   assert (pc==0x1d0a or len(caps)==len(medidas)) and not sends
   assert bytes(u.mem_read(base+4096,0x17000))==raw[4096:0x18000]
   v=dict(pc=hex(pc),ok=pc==0x2564 and abs(medidas[-1][-1])<=.2,dy=state[1],medidas=medidas,F8=pulsos,ganho=ganho,log=log.copy())
   if not v['ok']:break
   assert r(obj+8)==buf and not times and not sends
   vertical=False
   caps[:]=caps[-1:]
   log.clear()
   continue
  assert len(steps)>j,(hex(u.reg_read(UC_X86_REG_EIP)),caps,log,sends)
  if steps[-1][0]!='0x1aa8':break
  w(obj+8,0)
 assert bytes(u.mem_read(base+4096,0x17000))==raw[4096:0x18000]
 return v,steps,caps,sends,log,porta,leituras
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
