import sys
from capstone import Cs, CS_ARCH_X86, CS_MODE_16
b=open(sys.argv[1],'rb').read(); base=int(sys.argv[2],16); start=int(sys.argv[3],16); n=int(sys.argv[4],16)
org=int(sys.argv[5],16) if len(sys.argv)>5 else start
md=Cs(CS_ARCH_X86,CS_MODE_16)
for i in md.disasm(b[start-base:start-base+n], org):
    print("%06X  %-22s %s %s"%(i.address, i.bytes.hex(), i.mnemonic, i.op_str))
