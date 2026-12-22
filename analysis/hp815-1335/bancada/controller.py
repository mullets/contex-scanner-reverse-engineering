import real20 as m
from real20 import *
def support(uc,pc,size,data):
 s=uc.reg_read(UC_X86_REG_ESP);value=0
 if pc==base+0x168ce:value=obj+0x4000
 if pc==base+0x16a50:
  status=u.reg_read(UC_X86_REG_FPSW);t=(status>>11)&7
  mant,exp=u.reg_read(UC_X86_REG_FP0+t)
  value=int((-1 if exp>>15 else 1)*mant*2.**((exp&32767)-16383-63))
  u.reg_write(UC_X86_REG_FPSW,(status&~0x3800)|(((t+1)%8)<<11))
 uc.reg_write(UC_X86_REG_EAX,value&0xffffffff)
 uc.reg_write(UC_X86_REG_ESP,s+4);uc.reg_write(UC_X86_REG_EIP,r(s))
for addr in [base+0x168ce,base+0x16700,base+0x16a50]:u.hook_add(UC_HOOK_CODE,support,begin=addr,end=addr)
u.mem_map(0,4096)
m.gen=6
dlg=obj+0x5000
def skip(pc,n=0,value=0):
 def stub(u,a,k,data):
  s=u.reg_read(UC_X86_REG_ESP)
  u.reg_write(UC_X86_REG_EAX,value)
  u.reg_write(UC_X86_REG_ESP,s+4+n)
  u.reg_write(UC_X86_REG_EIP,r(s))
 u.hook_add(UC_HOOK_CODE,stub,begin=base+pc,end=base+pc)
for i in [0x168d4,0x16880,0x16886,0x1688c]:skip(i,4)
for i in [0x16838,0x16832,0x14500,0x30c0,0xe310,0x2970,0x5e00]:skip(i)
skip(0x1687a,4)
skip(0x16706,0)
u.mem_write(stop+64,b'\xb8\x02\x00\x00\x00\xc3')
def obs(uc,pc,size,data):
 off=pc-base
 log.append(hex(off))
 if off in [0x1aa8,0x1ace,0x1aee,0x1b3b,0x1b4f,0x6b1c,0x606e]:u.emu_stop()
 if off==0x1bf0:
  # Reuse fixed raster, simulate another capture without applying device adjustments
  j=len([e for e in log if e=='0x1bf0'])
  u.mem_write(buf,frames[min(j,len(frames)-1)].tobytes())
  u.reg_write(UC_X86_REG_ECX,obj)
  u.reg_write(UC_X86_REG_EIP,base+0x5310)
for i in [0x1aa8,0x1ace,0x1aee,0x1b3b,0x1b4f,0x6b1c,0x606e,0x1bf0,0x5e00,0x5ef0,0x6ba0,0x6cb0,0x6820,0x75b0,0x69fb,0x765d]:
 u.hook_add(UC_HOOK_CODE,obs,begin=base+i,end=base+i)
u.mem_protect(base+4096,0x17000,5)
def val(x):return struct.unpack('<d',u.mem_read(x,8))[0]
def test(z,d,extra=[],att=0,offset=0,second=0):
 global log,frames
 log=[];frames=[z]+extra
 u.mem_write(obj,bytes(0x6000));u.mem_write(sp-8192,bytes(12288))
 w(obj+0x4a8,second);w(dlg+0xd8,obj);w(obj+0x288,obj+0x3000);w(obj+0x3000,stop+64,stop+16)
 w(obj+0x458,obj+0x3500);u.mem_write(obj+0x3508,struct.pack('>I',d))
 w(base+0x1c40c,att);w(base+0x1b41c,0xffffffff)
 w(obj+0xa94,0xfffffc18);w(obj+0xaa0,1000)
 assert offset==0
 u.ctl_flush_tb()
 h,b=z.shape
 u.mem_write(buf,z.tobytes());w(obj+4,z.size,buf,b//2,b-b//2);w(obj+32,b,0,h,0,d,1)
 call(0x5310)
 gate=call(0x7160)&255
 if not gate:return ['gate_fail']
 for reg,v in [(UC_X86_REG_ESP,sp),(UC_X86_REG_EBP,dlg),(UC_X86_REG_ECX,obj),(UC_X86_REG_FPCW,0x37f),(UC_X86_REG_FPTAG,65535),(UC_X86_REG_FPSW,0)]:u.reg_write(reg,v)
 try:u.emu_start(base+0x1931,stop,count=30000000)
 except Exception:
  print(hex(u.reg_read(UC_X86_REG_EIP)),log);raise
 return [hex(u.reg_read(UC_X86_REG_EIP)-base),r(obj+0xb28),r(obj+0xb80),round(val(obj+0xb88),5),struct.unpack('<i',u.mem_read(obj+0xab8,4))[0],struct.unpack('<i',u.mem_read(obj+0xac4,4))[0],round(val(sp+0x18),5),r(sp+0x14)&255]
if __name__=='__main__':
 for d in [200,300,400,600]:
  z=raster(d,4.2,4)
  print(d,test(z,d),log,flush=True)
