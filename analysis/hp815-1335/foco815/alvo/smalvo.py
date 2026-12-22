from unicorn import *
from unicorn.x86_const import *
import struct, hashlib, numpy as np
from pathlib import Path
data=Path(__file__).with_name("SM.exe").read_bytes()
assert hashlib.sha256(data).hexdigest()=='ec2e487179c9e592dfaed2f1ea43a05435c10a98427e341ca487f34bac520b70'
o=0x100000;st=0x208000;end=0x300000;pic=o+0x60;target=o+0x4688;ds=0x180000;img=0x500000
# Conversão x87 para inteiro truncado, com restauração do modo de arredondamento.
FTOL=bytes.fromhex('83ec08 d93c24 668b0424 660d000c 6689442402 d96c2402 db5c2404 d92c24 83c404 58 99 c3')
def test(A,dpi,verbose=False):
 h,b,c=A.shape
 u=Uc(UC_ARCH_X86,UC_MODE_32)
 for a,n in [(o,0x90000),(st-0x8000,0x10000),(end,4096),(0x400000,0xb0000),(img,(A.size+4095)//4096*4096)]:u.mem_map(a,n)
 u.mem_write(0x400000,data[:0x65000]);u.mem_write(0x466000,data[0x65000:]);u.mem_protect(0x401000,0x54000,5)
 def w(a,*v):u.mem_write(a,struct.pack('<'+'I'*len(v),*[x&0xffffffff for x in v]))
 def r(a):return int.from_bytes(u.mem_read(a,4),'little')
 w(0x45547c,end+4);u.mem_write(end+4,b'\xc3')
 w(0x45548c,end+8);u.mem_write(end+8,b'\x31\xc0\xc3')
 w(0x455484,end+16);u.mem_write(end+16,FTOL)
 hp=0x120000;logs=[];samples=[]
 def stub(u,a,n,_):
  nonlocal hp
  sp=u.reg_read(UC_X86_REG_ESP)
  if a==0x452156:
   u.reg_write(UC_X86_REG_EAX,hp);hp+=r(sp+4)
  if a==end+4:
   msg=bytes(u.mem_read(r(sp+8),240)).split(b'\0')[0]
   if b"%s" in msg:return
   pars=struct.unpack("<"+"i"*msg.count(b'%'),u.mem_read(sp+12,msg.count(b'%')*4))
   logs.append(msg%pars)
   if verbose:print(logs[-1])
   return
  if a==0x41aff0 and r(sp+4)<0x500000 and r(sp+4)>0x400000:
   logs.append(bytes(u.mem_read(r(sp+4),240)).split(b'\0')[0])
   if verbose:print(logs[-1])
  if a in [0x412021,0x41214d]:
   samples.append(struct.unpack('<7i',u.mem_read(sp,28)))
   return
  if a in [0x440dd6,0x440d54]:u.emu_stop();return
  u.reg_write(UC_X86_REG_ESP,sp+4);u.reg_write(UC_X86_REG_EIP,r(sp))
 for pc in [0x41aff0,0x452156,end+4,0x440dd6,0x440d54,0x412021,0x41214d]:
  u.hook_add(UC_HOOK_CODE,stub,begin=pc,end=pc)
 for reg,v in [(UC_X86_REG_ESP,st),(UC_X86_REG_ECX,target),(UC_X86_REG_ESI,o),(UC_X86_REG_EBP,st+0x1000),(UC_X86_REG_EDI,o+0x5aa4),(UC_X86_REG_FPCW,0x37f),(UC_X86_REG_FPTAG,65535),(UC_X86_REG_FPSW,0)]:u.reg_write(reg,v)
 w(st,end);u.emu_start(0x410110,end)
 u.mem_write(img,A.tobytes())
 w(pic,A.size,A.size,img);w(pic+0x20,b,b*3,h);w(pic+0x30,dpi,2)
 w(o+0x1c0c,ds);w(st+0x1008,2)
 try:u.emu_start(0x440c79,end,count=180000000)
 finally:
  pc=u.reg_read(UC_X86_REG_EIP)
  if verbose: print(hex(pc))
 assert pc in (0x440dd6,0x440d54)
 assert u.mem_read(0x401000,0x54000)==data[4096:0x55000]
 if pc==0x440d54:assert u.mem_read(ds,0x2400)==u.mem_read(r(target+0x100),0x2400)
 colors=np.frombuffer(u.mem_read(ds,0x2400),'<f8').reshape((16,24,3))
 xy=np.frombuffer(u.mem_read(target+0x10c,16*24*8),'<i4').reshape((16,24,2))
 corners=np.frombuffer(u.mem_read(target+0x90,64),'<i4').reshape((8,2))
 return hex(pc),colors,xy,corners,logs,samples

def janela(width=42,classe=2,sem_incremento=True,cam=0):
 """Extrai o retângulo de SET WINDOW no ramo das folhas de classe 2."""
 sc=pic+0x288
 u=Uc(UC_ARCH_X86,UC_MODE_32)
 for a,n in [(o,0x90000),(st-0x8000,0x10000),(end,4096),(0x400000,0xb0000)]:u.mem_map(a,n)
 u.mem_write(0x400000,data[:0x65000]);u.mem_write(0x466000,data[0x65000:]);u.mem_protect(0x401000,0x54000,5)
 def w(a,*v):u.mem_write(a,struct.pack('<'+'I'*len(v),*[x&0xffffffff for x in v]))
 def bloco(ini,fim):
  u.emu_start(ini,fim,count=10000)
  assert u.reg_read(UC_X86_REG_EIP)==fim
 w(0x455484,end+16);u.mem_write(end+16,FTOL)
 w(sc,end+256);w(end+256,end+128,end+144)
 u.mem_write(end+128,bytes.fromhex('b802000000c3'))
 u.mem_write(end+144,bytes.fromhex('b806000000c3'))
 w(sc+0x1c8,ds);u.mem_write(ds+0x1c,struct.pack('>I',int(width*1200)))
 w(pic+0xf5c,cam)
 w(sc+0x3c,int(sem_incremento))
 for reg,v in [(UC_X86_REG_ESP,st),(UC_X86_REG_EBX,sc),(UC_X86_REG_ESI,pic),(UC_X86_REG_EBP,o),(UC_X86_REG_EAX,classe),(UC_X86_REG_FPCW,0x37f),(UC_X86_REG_FPTAG,65535),(UC_X86_REG_FPSW,0)]:u.reg_write(reg,v)
 if classe==2:bloco(0x43fe2f,0x43fe4d)
 else:bloco(0x43fe2f,0x43fe3b)
 bloco(0x402264,0x402339)
 rect=struct.unpack('<5d',u.mem_read(st+0x18,40))
 w(st+0x14,10);w(pic+0x30,200);u.reg_write(UC_X86_REG_EDI,1)
 bloco(0x4025ab,0x4027cb)
 bloco(0x402979,0x402994)
 cmd=tuple(struct.unpack('<4i',u.mem_read(sc+0x1ec,16)))
 assert u.mem_read(0x401000,0x54000)==data[4096:0x55000]
 return rect,cmd
if __name__=='__main__':
 for w in (36,40,42,42.4):
  for cl in (1,2):print(w,cl,janela(w,cl))
