import sys
B='/home/claude/agents/fpga/bin/'
def segs(name):
    b=open(B+name+'.img','rb').read()
    if name.startswith('SUEA'):
        o=0x200000-0x1CFF40; b=b[o+0x20:]
        return dict(k20=b[:0x3C0F2],k6=b[0x3C0F2:0x3C0F2+0x13256],cb=b[0x4F348:0x4F348+0x393D8])
    # legacy
    lens={'SUCA00_0007':None,'SUCA00_0026':None,'SUCA09_0018':0x393D8,'SUCA0A_0007':0x393D8,'SUCA_05_0014':0x1FBDC}
    cbl=lens[name]
    if cbl is None: cbl=0xC24B
    return dict(k20=b[:0x3C0F2],k6=b[0x3C0F2:0x3C0F2+0x7E81],cb=b[0x43F73:0x43F73+cbl])
if __name__=='__main__':
    import os
    os.makedirs('/home/claude/agents/fpga/bin/seg',exist_ok=True)
    for n in ['SUCA00_0007','SUCA00_0026','SUCA09_0018','SUCA0A_0007','SUCA_05_0014','SUEA0C_0003','SUEA0C_0005']:
        for k,v in segs(n).items():
            open('/home/claude/agents/fpga/bin/seg/%s.%s'%(n,k),'wb').write(v)
            rev=bytes(int('{:08b}'.format(x)[::-1],2) for x in v)
            def f(p): return v.find(p)
            print(n,k,len(v),'head',v[:12].hex(' '),'| AA995566 at',f(bytes.fromhex('aa995566')),'rev(55 99 aa 66) at',f(bytes.fromhex('5599aa66')))
