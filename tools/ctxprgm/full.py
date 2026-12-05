import re,struct
from capstone import *
d=open('/home/claude/fw/x_fw/CtxPrgm.exe','rb').read()
md=Cs(CS_ARCH_X86,CS_MODE_32); md.detail=False
strs={}
for m in re.finditer(rb'[\x20-\x7e]{3,}',d[0x24000:0x2d000]):
    strs[0x424000+0x400000-0x400000+m.start()+0x0]=m.group().decode()
strs={0x400000+0x24000+m.start():m.group().decode() for m in re.finditer(rb'[\x20-\x7e]{3,}',d[0x24000:0x2d000])}
imp={0x424484:'scanSendDiagnostic',0x424488:'scanGetNextScanner',0x42448c:'scanCloseLib',0x424490:'scanReadBuffer',0x424494:'scanWriteBuffer',0x424498:'scanRescanScsiBus',0x42449c:'scanOpenLib',0x4244a0:'scanReserveUnit',0x4244a4:'scanGetError',0x4244a8:'scanInquiryPage',0x4244ac:'scanOpenScanner',0x4244b0:'scanInquiry',0x4244b4:'scanGetHardwareType',0x4244b8:'scanCloseScanner'}
import sys
lo,hi=0x401000,0x40b000
out=open('ctx.asm','w')
for i in md.disasm(d[lo-0x400000:hi-0x400000],lo):
    s=''
    for m in re.finditer(r'0x[0-9a-f]{6,8}',i.op_str):
        v=int(m.group(),16)
        if v in strs: s+='  ; "%s"'%strs[v][:70]
        if v in imp: s+='  ; '+imp[v]
    out.write('%06X  %-14s %s %s%s\n'%(i.address,i.bytes.hex()[:14],i.mnemonic,i.op_str,s))
