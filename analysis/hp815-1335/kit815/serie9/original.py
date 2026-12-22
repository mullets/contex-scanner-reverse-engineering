from pathlib import Path
import struct as st,hashlib
import numpy as np
from unicorn import *
from unicorn.x86_const import *
dll=Path('orig02885/Cam_Ajst.dll')
raw=dll.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='cf27f0d4f5fde6a22b572c7d7557702ffe8f3842292195fb541e76d09d915dc5'
u=Uc(UC_ARCH_X86,UC_MODE_32)
u.mem_map(0,0x10000,3);u.mem_map(0x100000,0x800000)
base=0x11050000
u.mem_map(base,0x34000,3);u.mem_write(base,raw);u.mem_protect(base+4096,0x23000,5)
q=0x280000;v=0x290000;data=0x300000;o=0x390000
def w(p,val,t='I'):u.mem_write(p,st.pack('<'+t,val))
def get(p,t='I'):return st.unpack('<'+t,u.mem_read(p,st.calcsize('<'+t)))[0]
def reg(k,x):u.reg_write(k,x)
def string(addr):return bytes(u.mem_read(addr,100)).split(b'\x00')[0].decode('ascii')
def call(p,*args,end=0x800000,ecx=o):
 for i,val in enumerate([end,*args]):w(0x700000+i*4,val)
 for k,val in [(UC_X86_REG_ESP,0x700000),(UC_X86_REG_ECX,ecx),(UC_X86_REG_FPCW,895)]:reg(k,val)
 try:u.emu_start(p,end,count=10000000)
 except:print('EIP',hex(u.reg_read(UC_X86_REG_EIP)),'caller',hex(get(u.reg_read(UC_X86_REG_ESP))));raise
 assert u.reg_read(UC_X86_REG_EIP)==end,hex(u.reg_read(UC_X86_REG_EIP))
 return u.reg_read(UC_X86_REG_EAX)
def api(i,code):
 entry=0x810000+64*(i-0x4000)
 w(0x11070000+i,entry)
 u.mem_write(entry,bytes.fromhex(code))
 return entry
# Win32, MSVCRT and MFC imports. Formatting calls inspect strings chosen by the original code.
for i in (0x41cc,0x41b4,0x41b0):api(i,'89c8 c20400')
api(0x4184,'c3');api(0x410c,'c3')
api(0x4124,'b800005c00 c3')
api(0x43c8,'31c0 c3');api(0x4088,'c20400');api(0x4094,'31c0 c21800')
api(0x40a0,'8b44240c c21000');api(0x409c,'b801000000 c21000')
api(0x41ec,'c20c00')
api(0x41e8,'8b442404 8b542408 89148500006000 c20800')
messages=[]
def handler(u,pc,n,i):
 sp=u.reg_read(UC_X86_REG_ESP)
 if i==0x408c:
  buf=b'C:\\Program Files\\Contex\\SCANtest6\\SCANtst6.exe\0'
  u.mem_write(get(sp+8),buf)
  reg(UC_X86_REG_EAX,len(buf)-1)
 if i==0x40a4:
  default=string(get(sp+12)).encode('ascii')
  u.mem_write(get(sp+16),default+b'\0')
  reg(UC_X86_REG_EAX,len(default))
 if i==0x43d4:
  fmt=get(sp+8)
  if fmt==0x11079a2c:messages.append([chr(get(sp+12)),get(sp+16,'d'),string(get(sp+24))])
  if fmt==0x11079a10:messages.append(['AB',get(sp+20,'d'),string(get(sp+28))])
  u.mem_write(get(sp+4),b'\0')
for i,code in [(0x408c,'c20c00'),(0x40a4,'c21800'),(0x43d4,'31c0 c3')]:
 a=api(i,code)
 u.hook_add(UC_HOOK_CODE,handler,i,a,a)
for j,val in enumerate([2,6,0x5d0000,1,0,0,0,0,0,0,0]):
 p=0x830000+16*j;w(v+100+4*j,p);u.mem_write(p,b'\xb8'+st.pack('<I',val)+b'\xc3')
w(v,v+100);w(v+0x1d0,v+500);w(v+508,0xa5010000)
w(v+0x1c8,v+800);u.mem_write(v+828,st.pack('>I',50400))
u.mem_write(0x5d0000,b'hp 815mfp\0')
u.mem_write(0x1107aa30,b'log\0')
def load(arr,init=True):
 arr=np.asarray(arr,'u1')
 assert arr.shape==(21360,)
 u.mem_write(data,arr.tobytes())
 if init:
  u.mem_write(q,bytes(0x1000));u.mem_write(o,bytes(0x1000))
  for j,x in [(0x1c,64080),(0x154,1),(0x18c,21360),(0x194,21360),(0x188,0x520000),(0x14,v),(0x15c,data),(0x164,data),(0x24,32040),(0x28,32040),(0x38,21360),(0x48,421),(0x4c,2),(0x160,data)]:w(q+j,x)
  call(0x11058a50,v,q)
  call(0x11058b50)
  assert [get(o+i,'d') for i in [0x2e0,0x2e8]]==[.7,.8]
  assert [get(o+i) for i in [0x310,0x314]]==[30,8]
  call(0x11057dc0,ecx=q)
def focus(arr,init=True):
 load(arr,init)
 messages.clear()
 ret=call(0x11059470,0x5e0000)&255
 return ret,[get(q+j) for j in [0x1a8,0x198,0x1ac,0x19c]],list(messages)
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
def verify():
 assert u.mem_read(base+4096,0x23000)==raw[4096:0x24000] and dll.read_bytes()==raw
if __name__=='__main__':
 a=np.fromfile('G6C2W42_OpticalAdjustpattern.CON','u1')[481:].reshape(-1,3)[:,1].copy()
 print(focus(a));print(scope(a));verify()
