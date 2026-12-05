import struct,sys,collections,bisect
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
b=open('/home/claude/fw/out/6G_1094.bin','rb').read(); base=0x20000
CODE_END=0xD6A9A
def callers(tgt):
    res=[]
    for i in range(min(len(b),CODE_END)-5):
        if b[i]==0xE8:
            rel=struct.unpack_from('<i',b,i+1)[0]
            if base+i+5+rel==tgt: res.append(base+i)
    return res
def prev_push(a):
    # scan back up to 12 bytes for push imm8 / imm32 right before call (possibly followed by other pushes)
    out=[]
    for back in range(2,24):
        s=a-back
        o=s-base
        if b[o]==0x6a and back==2: out.append((b[o+1] if b[o+1]<0x80 else b[o+1]-256)); 
        if b[o]==0x68 and back==5: out.append(struct.unpack_from('<I',b,o+1)[0])
    return out
if __name__=='__main__':
    tgt=int(sys.argv[1],16)
    for a in callers(tgt):
        print('%X'%a, [hex(x) for x in prev_push(a)])
