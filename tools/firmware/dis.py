import sys
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
p=sys.argv[1]; base=int(sys.argv[2],16); start=int(sys.argv[3],16); ln=int(sys.argv[4],16)
b=open(p,'rb').read()
md=Cs(CS_ARCH_X86,CS_MODE_32)
code=b[start-base:start-base+ln]
for i in md.disasm(code,start):
    print('%06X  %-22s %s %s'%(i.address,i.bytes.hex(),i.mnemonic,i.op_str))
