"""Observação dos operandos, sem escrita em memória nem registradores do convidado."""
from medir27 import *
import struct, motor, math
def auditar(c):
    logs=[]
    orig=motor.Uc
    def hook(u,pc,size,_):
        def i(a):return struct.unpack('<i',u.mem_read(a,4))[0]
        def h(a):return list(struct.unpack('<10d',u.mem_read(a,80)))
        etapa=i(motor.frame+0x51f0+0x198)
        if pc==0x100215dd:
            base=u.reg_read(motor.UC_X86_REG_ESI)
            logs.append([etapa,i(base+16),i(base),i(base+32),i(base+0x300),h(base+0x78)])
        if pc==0x10021653 and u.reg_read(motor.UC_X86_REG_EDI)==u.reg_read(motor.UC_X86_REG_ESI):
            logs[-1].append(h(u.reg_read(motor.UC_X86_REG_ECX)))
    def observar(*a,**kw):
        u=orig(*a,**kw)
        for p in (0x100215dd,0x10021653):
            u.hook_add(motor.UC_HOOK_CODE,hook,begin=p,end=p)
        return u
    motor.Uc=observar
    try:
        d=one(c)
    finally:
        motor.Uc=orig
    return d[0][0],d[3],logs
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        with (here/'pos.tmp').open('w') as f:
            for z in pool.map(auditar,[tuple(list(casos())[k]) for k in [0,2,11,18]]):
                print(json.dumps(z,default=float),file=f,flush=True)
