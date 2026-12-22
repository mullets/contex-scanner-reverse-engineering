"""Adaptador de dispositivo do ensaio. O SM original executa a conversão 0x425690."""
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP
import numpy as np

def iniciar(s,o,gen=6,color=1):
    """Instala apenas o dispositivo simulado em memória alocada pela bancada."""
    assert gen in (5,6) and color in (0,1)
    # Tabela virtual original e dois buffers de identificação já em cache.
    dev=s.alloc(0x400)
    ident,config=dev+0x280,dev+0x300
    vt=0x456500
    assert [s.r(vt+x) for x in (4,12,16)]==[0x42cbd0,0x42da20,0x42da30]
    s.w(dev,vt)
    s.w(dev+0x1c0,ident)
    s.w(dev+0x1c8,config)
    s.write(ident+4,b'\x2d')
    s.write(ident+0x31,bytes([gen]))
    s.write(config+8,bytes([color]))
    s.w(o+0x1638,dev)
    s.write(o+0x4e8,b'\x01')
    s._nativo={'geracao':gen,'cor':color,'dispositivo':dev,'chamadas':[]}
    def ler_antes(u,p,n,d):
        estado=s._nativo
        if p==0x424553:
            estado['antes']=np.vstack([s.dd(o+off,3) for off in (0x498,0x4d0)]).tolist()
        elif p==0x425690:
            sp=s.get(UC_X86_REG_ESP)
            estado['chamadas'].append([hex(s.r(sp)),s.r(sp+4)])
    for pc in (0x424553,0x425690):
        s.u.hook_add(UC_HOOK_CODE,ler_antes,begin=pc,end=pc)
    return dev

def ler(s,o):
    """Devolve trios branco/preto e comprova a transformação contra a tabela interna."""
    st=dict(s._nativo)
    s.check()
    if not st['chamadas']:
        st['convertido']=False
        return st
    gen=st['geracao']
    assert st['chamadas']==[['0x4245d7',gen],['0x4246b7',gen]]
    coef=s.dd(0x4561d8 if gen>5 else 0x456190,9).reshape(3,3)
    previsto=np.array(st['antes'])@coef
    depois=np.vstack([s.dd(o+off,3) for off in (0x498,0x4d0)])
    aplicado=np.vstack([s.dd(o+off,3) for off in (0x420,0x440)])
    assert np.allclose(previsto,depois,rtol=0,atol=1e-9)
    assert np.array_equal(depois,aplicado)
    st.update(convertido=True,branco=depois[0].tolist(),preto=depois[1].tolist())
    return st
