"""Original x86 proxy branches, initialized flag and synthetic callback. Not real XP/driver."""
import sys,struct,re,csv
from pathlib import Path
import pefile
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32
from unicorn.x86_const import *
root=Path(sys.argv[1]);out=Path(sys.argv[2])
pack=lambda n:struct.pack('<I',n&0xffffffff)
rows=[]; skips=[]
for f in sorted(root.rglob('ctx_ldr.dll')):
 p=pefile.PE(str(f));base=p.OPTIONAL_HEADER.ImageBase;im=p.get_memory_mapped_image()
 u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(base,(len(im)+4095)&~4095);u.mem_write(base,im)
 u.mem_map(0x20000000,0x10000);u.mem_map(0x30000000,0x1000);end=0x30000800;cb=0x30000000
 for s in p.DIRECTORY_ENTRY_EXPORT.symbols:
  if not s.name or not s.name.startswith(b'scanGet'):continue
  name=s.name.decode();b=p.get_data(s.address,64)
  if b.startswith(b'\x80\x3d'):flag=struct.unpack_from('<I',b,2)[0];offset=45
  elif b.startswith(b'\xa1') and b[5:7]==b'\x85\xc0':flag=struct.unpack_from('<I',b,1)[0];offset=14
  else:skips.append((str(f.relative_to(root)),name));continue
  t=b[offset:]
  if t[:1]!=b'\xa1' or t[5:7]!=b'\x85\xc0':skips.append((str(f.relative_to(root)),name));continue
  slot=struct.unpack_from('<I',t,1)[0]
  if t[7:12]==b'\x75\x01\xc3\xff\xe0':fallback=0
  elif t[7:10]==b'\x75\x06\xb8' and t[14:17]==b'\xc3\xff\xe0':fallback=struct.unpack_from('<I',t,10)[0]
  else:skips.append((str(f.relative_to(root)),name));continue
  for mark in [None,0,0x47,0xffffffff,0x12345678]:
   u.mem_write(flag,pack(1));u.mem_write(slot,pack(0 if mark is None else cb))
   if mark is not None:u.mem_write(cb,b'\xb8'+pack(mark)+b'\xc3')
   u.ctl_remove_cache(cb,cb+16)
   esp=0x20008000;u.mem_write(esp,pack(end));u.reg_write(UC_X86_REG_ESP,esp);u.reg_write(UC_X86_REG_EAX,0x55555555)
   u.emu_start(base+s.address,end,count=100)
   actual=u.reg_read(UC_X86_REG_EAX);expected=fallback if mark is None else mark
   rows.append(dict(file=str(f.relative_to(root)),export=name,callback='absent' if mark is None else hex(mark),expected=hex(expected),actual=hex(actual),pass_test=actual==expected and u.reg_read(UC_X86_REG_EIP)==end))
with (out/'xp_proxy_branches.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print('tests',len(rows),'passed',sum(r['pass_test'] for r in rows),'skipped',skips)
