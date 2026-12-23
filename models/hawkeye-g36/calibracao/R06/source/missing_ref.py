"""Emulates the missing-reference branch in Cam_Ajst.dll, after INI resolution.
sprintf/fopen/report routine stubbed; existing files never opened by this test.
"""
import sys,json,struct
from pathlib import Path
import pefile
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import *
ROOT=Path(sys.argv[1]); out=[]
for ver,delta in [('793-33937',-16),('796-44461',0)]:
 p=pefile.PE(str(ROOT/('SCANtest'+ver)/'inner/TargetDir/Cam_Ajst.dll'))
 base=p.OPTIONAL_HEADER.ImageBase; im=p.get_memory_mapped_image(); u0=None
 for ref in ['G6C1W36_OpticalAdjustpattern.CON','G6_H_C2W42_OpticalAdjustpattern.CON']:
  u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(base,(len(im)+4095)&~4095);u.mem_write(base,im)
  u.mem_map(0x20000000,0x10000);u.mem_map(0x30000000,0x1000);esp=0x20008000
  fmt=0x30000000;fopen=0x30000010; report=0x100113a0
  u.mem_write(0x1003f15c,struct.pack('<I',fopen));u.reg_write(UC_X86_REG_EDI,fmt);u.reg_write(UC_X86_REG_ESP,esp)
  def s(a):
   r=bytearray()
   for i in range(1024):
    b=u.mem_read(a+i,1)[0]
    if not b:return r.decode('latin1')
    r.append(b)
   raise ValueError('unterminated')
  def put(a,v):u.mem_write(a,v.encode('latin1')+b'\0')
  put(esp+0x6b8,ref);put(esp+0x7bc,'C:\\Program Files\\Contex\\SCANtest\\')
  log=[]
  def hook(u,a,size,d):
   if a not in (fmt,fopen,report):return
   st=u.reg_read(UC_X86_REG_ESP)
   read=lambda i:struct.unpack('<I',u.mem_read(st+4*i,4))[0]
   if a==fmt:
    dest,pattern=read(1),s(read(2));n=pattern.count('%s');v=pattern%tuple(s(read(i+3)) for i in range(n));put(dest,v);rv=len(v)
   elif a==fopen:
    log.append({'fopen':s(read(1)),'mode':s(read(2)),'mock_result':0});rv=0
   else:
    log.append({'report':s(read(1))});rv=0
   u.reg_write(UC_X86_REG_EAX,rv);u.reg_write(UC_X86_REG_ESP,st+4);u.reg_write(UC_X86_REG_EIP,read(0))
  u.hook_add(UC_HOOK_CODE,hook)
  u.emu_start(0x100159af+delta,0x10015dd6+delta,count=5000)
  assert u.reg_read(UC_X86_REG_EIP)==0x10015dd6+delta
  assert u.reg_read(UC_X86_REG_EAX)&255==0
  assert log[0]['mode']=='rb' and 'Could not find' in log[1]['report']
  out.append({'version':ver,'ref':ref,'trace':log,'low_byte_return':0})
Path(sys.argv[2]).write_text(json.dumps(out,indent=2)); print(json.dumps(out,indent=2))
