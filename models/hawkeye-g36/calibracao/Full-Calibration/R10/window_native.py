"""Native SM 3185 IT8 window dimensions, before SET WINDOW quantization."""
import pefile,struct,json,hashlib,sys
from unicorn import *
from unicorn.x86_const import *
from marker_native import SHA
raw=open(sys.argv[1],'rb').read();assert hashlib.sha256(raw).hexdigest()==SHA
u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(0x400000,0xb0000);u.mem_write(0x400000,pefile.PE(data=raw).get_memory_mapped_image());u.mem_map(0x100000,0x10000)
p=0x102000;st=0x108000;end=0x100000
results=[]
for width in [36,40,42]:
 u.reg_write(UC_X86_REG_ESP,st);u.reg_write(UC_X86_REG_FPCW,0x37f);u.reg_write(UC_X86_REG_FPTAG,65535)
 u.mem_write(st,struct.pack('<6I',end,width,p,p+8,p+16,p+24))
 u.emu_start(0x410250,end,count=100)
 a=struct.unpack('<4d',u.mem_read(p,32));results.append(dict(width_in=width,rectangle_in=a))
print(json.dumps(results,indent=2))
