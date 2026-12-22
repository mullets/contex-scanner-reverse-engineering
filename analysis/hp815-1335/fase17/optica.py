from perfis import raster,a,csv
from firmware import FW
from pathlib import Path
import numpy as np,hashlib,struct as st
from unicorn import *
from unicorn.x86_const import *
u=Uc(UC_ARCH_X86,UC_MODE_32)
raw=Path('../Cam_Ajst.dll').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='93098683539d4086dd5c4cf9404d70dd8e6c241fa07bec2dceb31bf255f1d8f8'
u.mem_map(0x11050000,0x40000,3)
u.mem_write(0x11050000,raw)
u.mem_protect(0x11051000,0x23000,5)

u.mem_map(0x100000,0x800000)
o=0x200000
def w(p,v,t='I'):u.mem_write(p,st.pack('<'+t,v))
def get(p,t='I'):return st.unpack('<'+t,u.mem_read(p,st.calcsize('<'+t)))[0]
def call(p,*args,end=0x800000,ecx=o):
 for i,v in enumerate([end,*args]):w(0x700000+i*4,v)
 for k,v in [(UC_X86_REG_ESP,0x700000),(UC_X86_REG_ECX,ecx),(UC_X86_REG_FPCW,895)]:u.reg_write(k,v)
 try:u.emu_start(p,end,count=10000000)
 except:print(hex(u.reg_read(UC_X86_REG_EIP)));raise
 assert u.reg_read(UC_X86_REG_EIP)==end,hex(u.reg_read(UC_X86_REG_EIP))
 return u.reg_read(UC_X86_REG_EAX)

u.mem_write(0x1107aa30,b'log\0')
for slot,addr,code in [(0x110743c8,0x810000,'31c0c3'),(0x110743d4,0x810000,'31c0c3'),(0x110741ec,0x830000,'c20c00'),(0x110741e8,0x840000,'8b442404 8b542408 89148500006000 c20800')]:
 w(slot,addr);u.mem_write(addr,bytes.fromhex(code))
q,v,data=0x280000,0x290000,0x300000
def prepare(line):
 u.mem_write(q,bytes(4096))
 u.mem_write(data,line.tobytes())
 for j,val in enumerate([2,6,50400,0,0,0,0,0,0,0,0]):
  p=0x850000+16*j;w(v+100+4*j,p);u.mem_write(p,b'\xb8'+st.pack('I',val)+b'\xc3')
 w(v,v+100)
 for j,x in [(0x1c,64080),(0x154,1),(0x18c,21360),(0x194,21360),(0x188,0x520000),(0x14,v),(0x15c,data),(0x164,data),(0x24,32040),(0x28,32040),(0x38,21360),(0x48,421),(0x4c,2),(0x160,data)]:w(q+j,x)

def measure():
 obj=0x390000
 u.mem_write(obj,bytes(0x500))
 for k,t in [(0x358,q),(0x35c,v),(0x310,30),(0x314,10),(0x68,0x5c0000)]:w(obj+k,t)
 call(0x11057dc0,ecx=q)
 edges=[get(q+k) for k in (0x1a8,0x198,0x1ac,0x19c)]
 ret=call(0x11058c60,ecx=obj)&255
 return edges,ret,[get(obj+i) for i in [0,4,16,20]]
def reg(k,x):u.reg_write(k,x)
def scope(arr):
 arr=np.asarray(arr,'u1')
 n=len(arr);assert n<=65532 and n%2==0
 obj=0x400000;esp=0x700000;dst=0x600000;ptr=0x550000
 u.mem_write(ptr,arr.tobytes()+bytes(65532-n))
 reg(UC_X86_REG_ESI,obj);reg(UC_X86_REG_EDI,0x590000)
 w(0x590000,n);w(esp+16,ptr)
 call(0x1105a670,end=0x1105a688)
 assert u.mem_read(obj+0x401a8,n)==arr.tobytes()
 # MFC drawing replacements capture ordinate by column
 for offset,value in [(0x40188,n),(0x4018c,256),(0x401a4,n),(0x9c,n//2),(0x501a4,6),(0x4019c,0)]:w(obj+offset,value)
 reg(UC_X86_REG_ESI,obj);reg(UC_X86_REG_EDI,0x590000)
 u.mem_write(dst,b'\xff'*(4*n))
 call(0x1105bb8d,end=0x1105bcb8)
 ys=np.frombuffer(u.mem_read(dst,4*n),'<i4')
 return int(np.sum(256-ys!=arr))
if __name__=='__main__':
 lo,hi,lo2,hi2=FW().bounds()[:4]
 with open('fase17/optica.csv','w') as f:
  wri=csv.writer(f);wri.writerow('altura sigma retorno9 limites picos divergencias10'.split())
  for r in csv.DictReader(open('fase17/varredura.csv')):
   y,b=map(float,[r['altura_mm'],r['sigma_mm']])
   x=raster(1200,b,'con',dy=y-60)[:,1].copy()
   for line,(i,j) in zip(x.reshape(2,-1),[(lo,hi),(lo2,hi2)]):line[:i]=0;line[j:]=0
   prepare(x);edges,ret,peaks=measure()
   wri.writerow([y,b,ret,edges,peaks,scope(x)])
 assert u.mem_read(0x11051000,0x23000)==raw[4096:0x24000]
