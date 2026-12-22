import sys,struct,glob,fitz,numpy as np,csv
from unicorn import *
from unicorn.x86_const import *
from scipy.ndimage import gaussian_filter
u=Uc(UC_ARCH_X86,UC_MODE_32)
o=0x100000;st=0x208000;end=0x300000;arr=0x110000;buf=0x120000;out=0x119000
for a,n in [(o,0x40000),(st-0x8000,0x10000),(end,4096),(0x400000,0xb0000)]:u.mem_map(a,n)
u.mem_write(0x400000,open('SM.exe','rb').read())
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
 assert pc in (0x424877,0x424111)
 return hex(pc)
from pathlib import Path
import hashlib
data=Path('SM.exe').read_bytes()
assert hashlib.sha256(data).hexdigest()=='ec2e487179c9e592dfaed2f1ea43a05435c10a98427e341ca487f34bac520b70'
def run(pdf,case,dx,x):
 z=np.pad(x,((0,0),(0,200)),constant_values=255)[:,6800+dx:8400+dx].copy()
 if case=='blur':z=gaussian_filter(z,2)
 if case=='contraste':z=(60+.52*z).astype('u1')
 if case=='branco':z[:]=255
 if case=='ruido':z=np.clip(z+np.random.default_rng(815).normal(0,9,z.shape),0,255).astype('u1')
 if case=='inclinado':
  from scipy.ndimage import rotate
  z=rotate(z,.4,reshape=False,order=1,cval=255)
 if case=='zoomB':
  ax=(965+10002)/2
  c=ax-1102.26766
  center=c/16.55610423*200/25.4+4200-6800-dx
  xp=np.arange(z.shape[1])
  xx=center+(xp-center)/1.0006
  z=np.array([np.interp(xx,xp,y,left=255,right=255) for y in z],'u1')
 if case=='escala':z=z[:,np.clip(np.rint(np.arange(1600)*.997).astype(int),0,1599)]
 pc=test(case,z)
 version=r(o+0x4f4)
 fname=bytes(u.mem_read(o+0x4fc,12)).split(b'\0')[0].decode('ascii','replace')
 lab=struct.unpack('<6d',u.mem_read(o+0x560,48))
 wiz='-'
 if version==2 and pc=='0x424111':
  w(o+0x1c08,o);u.reg_write(UC_X86_REG_EBP,o);u.reg_write(UC_X86_REG_EAX,0);u.reg_write(UC_X86_REG_ESP,st)
  u.emu_start(0x43fe52,0x440185,count=200000)
  assert u.reg_read(UC_X86_REG_EAX)==o and u.reg_read(UC_X86_REG_EIP)==0x440185
  wiz='0x440185'
 assert u.mem_read(0x401000,0x54000)==data[4096:0x55000]
 return [pdf,case,dx,len(z),r(out),version,fname,*lab,pc,wiz,*list(u.mem_read(o+0x4f8,4))]
if __name__=='__main__':
 with open('marcador.csv','w') as f:
  wcsv=csv.writer(f);wcsv.writerow('pdf caso dx altura classe versao it8 Lw aw bw Lb ab bb extrator assistente f0 f1 f2 f3'.split())
  for pdf,name,sha in [('R20','CAMP_HP815_4200_Contex_R20.pdf','35b27be2ea3787b577a17cee67ea45b697afbe5aa1463509888b54c740c439b0'),('R03','CAMP_HP815_Ajuste_Optico_R03.pdf','0d46d354f050f8475ec1d3fabe2166937d50f000f84e04525ff8a30b46faa44c'),('R01','CAMP_HP815_Foco_R01.pdf','85141b9762e13de557f55a46f309d8a14af2132cebcc54137d56b572e5320049')]:
   path=Path('..')/name
   assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
   doc=fitz.open(path)
   pix=doc[0].get_pixmap(dpi=200,colorspace=fitz.csGRAY)
   A=np.frombuffer(pix.samples,'u1').reshape(pix.height,pix.width)
   start=(pix.width-8400)//2
   A=A[:,start:start+8400]
   for h in ([3200,2600,1600] if pdf=='R20' else [pix.height]):
    for dx in [0,-160,160]:
     for case in (['normal','blur','contraste','ruido','branco','inclinado','escala','zoomB'] if pdf=='R20' else ['normal']):
      v=run(pdf,case,dx,A[:h]);wcsv.writerow(v);f.flush()
