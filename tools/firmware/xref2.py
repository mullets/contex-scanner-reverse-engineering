import sys,struct
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
p=sys.argv[1]; base=int(sys.argv[2],16); lo=int(sys.argv[3],16); hi=int(sys.argv[4],16); ctx=int(sys.argv[5]) if len(sys.argv)>5 else 0x28
b=open(p,'rb').read()
md=Cs(CS_ARCH_X86,CS_MODE_32)
for i in range(len(b)-5):
    if b[i]==0xE8:
        rel=struct.unpack_from('<i',b,i+1)[0]
        t=base+i+5+rel
        if lo<=t<=hi:
            a=base+i
            print('--- call %X -> %X'%(a,t))
            # show preceding bytes disassembled (best effort: try offsets)
            for back in range(ctx,ctx+16):
                s=a-back
                ins=list(md.disasm(b[s-base:a-base+5],s))
                if ins and ins[-1].address==a:
                    for x in ins[-9:]: print('   %06X %s %s'%(x.address,x.mnemonic,x.op_str))
                    break
