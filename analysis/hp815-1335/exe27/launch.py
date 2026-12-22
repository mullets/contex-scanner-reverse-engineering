from unicorn.x86_const import *
from pathlib import Path
import pefile,hashlib
exe=Path('SCANtst6.exe').read_bytes()
assert hashlib.sha256(exe).hexdigest()=='36ca6328d647570e1ade6c859e38a10905b8fc36e31961154eb14754ed65edbd'
dll=pefile.PE('CamAdjWz.dll')
exports={s.name:s.address+dll.OPTIONAL_HEADER.ImageBase for s in dll.DIRECTORY_ENTRY_EXPORT.symbols}
def launch(u,get,w,reg,setreg,api,span,frame,token,index):
 u.mem_write(0x400000,exe[:0x1a000]);u.mem_protect(0x401000,0x14000,5)
 sp=UC_X86_REG_ESP;ax=UC_X86_REG_EAX;cx=UC_X86_REG_ECX
 app,node,module=0x530000,0x540000,0x550000
 setreg(sp,0x610000);setreg(UC_X86_REG_EBP,app);setreg(ax,node)
 w(node+8,module);w(module,0x10000000)
 api(0x2f164,'b800005600c20c00')
 span(0x40f4e5,0x40f4f6)
 name=bytes(u.mem_read(get(reg(sp)+4),64)).split(b'\0')[0]
 assert get(reg(sp))==0x10000000
 setreg(ax,exports[name]);setreg(sp,reg(sp)+8)
 span(0x40f4fc,0x40f586)
 lst=reg(UC_X86_REG_ESI)
 assert get(lst+12)==1
 span(0x40f586,0x40f5a3)
 obj=reg(UC_X86_REG_EBX)
 assert get(obj)==0x1002f64c and get(get(obj)+4)==0x100037e0
 # Model one selected plugin. Handle token is the output of enumeration.
 w(app+0x35c,node);w(node+8,obj);w(node,0)
 for j in range(index):w(node-16*(j+1),node-16*j)
 w(app+0x35c,node-16*index)
 setreg(UC_X86_REG_ESI,app);w(reg(sp)+0x34,token)
 span(0x40c3c3,0x40c3cd)
 setreg(cx,app);setreg(sp,frame+0xd8a0);w(reg(sp)+4,index)
 span(0x40ed00,0x10003801)
 assert reg(sp)==frame and get(frame+0xd894)==0x40ed27 and get(frame+0xd898)==get(app+0x354)==token
 for slot,code in [(0x138,'89c8c20800'),(0x18c,'31c0c20400'),(0x190,'31c0c20800'),(0x154,'31c0c3'),(0x1c8,'31c0c3'),(0x2e0,'31c0c21000')]:api(0x2f000+slot,code)
 assert u.mem_read(0x401000,0x14000)==exe[4096:0x15000]
 for i in (0x2f1bc,0x2f1c0,0x2f248):api(i,'89c8c20400')
 for i,code in [(0x184,"89c8c20400"),(0x180,"8b442404c20c00"),(0x234,"8b442404c20c00"),(0x17c,"89c8c20400"),(0x24c,"c3"),(0x194,"89c8c20400")]:api(0x2f000+i,code)
 span(0x10003801,0x100038c1)
 assert reg(sp)==frame-8
 setreg(sp,frame)
 return [name.decode(),hex(exports[name]),hex(get(obj)),hex(get(get(obj)+4)),hex(get(frame+0xd894)),token,index]
