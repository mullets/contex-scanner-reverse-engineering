from versao import *
from unicorn import *
from unicorn.x86_const import *
import struct as S
from pathlib import Path
import configparser
def setup(u,api,get,reg,call,ui,host,q):
 cfg=configparser.ConfigParser(strict=False,interpolation=None)
 text=(folder/'SCANtst6.ini').read_text(encoding="latin1").split('[Camera_Adjust_Wizard]')[1].split('[')[0]
 cfg.read_string('[Camera_Adjust_Wizard]'+text)
 opts=[]
 def st(addr):return bytes(u.mem_read(addr,100)).split(b'\0')[0].decode('latin1')
 def crt(u,pc,n,slot):
  sp=reg(UC_X86_REG_ESP)
  if slot==0x2f04c:
   section,key,default,dst,size,path=S.unpack('<6I',u.mem_read(sp+4,24))
   assert st(path).endswith("SCANtst6.ini")
   val=cfg.get(st(section),st(key),fallback=st(default))
   opts.append([st(key),val])
   data=val.encode('latin1')[:size-1]
   u.mem_write(dst,data+b'\0');u.reg_write(UC_X86_REG_EAX,len(data))
  elif slot==0x2f2ac:u.mem_write(0x560800,S.pack('<d',float(st(get(sp+4)))))
  else:u.reg_write(UC_X86_REG_EAX,int(st(get(sp+4))))
 handles=[]
 for i,code in [(0x2f04c,'c21800'),(0x2f2ac,'dd0500085600c3'),(0x2f2b0,'c3')]:
  api(i,code);p=get(0x10000000+i)
  handles.append(u.hook_add(UC_HOOK_CODE,crt,i,p,p))
 call(0x1000c190,ui)
 for h in handles:u.hook_del(h)
 api(0x2f04c,'31c0 c21800')
 assert get(ui+0x1d0)==q+0x158
 return [opts,S.unpack('<4d',u.mem_read(host+0xc8,32)),get(ui+0x198),get(ui+0x25e8)&255]
