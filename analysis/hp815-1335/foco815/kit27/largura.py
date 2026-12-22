"""Sensibilidade a efeito de foco sobre a ampliação, em cópias independentes."""
from rever import *
import itertools,os,hashlib
sys.path.insert(0,str(base/'kit9'))
# A mesma Cam_Ajst.dll 02885 foi carregada por par a partir de serie9.
import original as dll,vetorial
def caso(op):
    nome,delta,g=op
    par=deepcopy(g)
    par[0][3]+=delta
    inicio=b.norm(par)
    ok,r=b.etapa(nome,par,0,'sensibilidade',True)
    regs=[]
    if ok:
        for cam in (0,1):
            ok2,r2=b.etapa(nome,par,cam,'releitura',False)
            regs.append([ok2,r2[5],r2[-1]])
            ok=ok and ok2
    os.chdir(base/'kit9')
    try:
        ret,_,avisos=dll.focus(vetorial.projecao(par),True)
        dll.verify()
    finally:os.chdir(base)
    return dict(caso=nome,delta=delta,base=g,inicial=inicio,final=b.norm(par),ok27=bool(ok),sinal=r[-1],etapas=r[15],ultima=r[5],zoom=r[9],erro_antes=r[10],erro_depois=r[11],releituras=regs,leituras=avisos,ok9=ret==1 and all(m=='OK' for _,v,m in avisos) and len(avisos)==3)
if __name__=='__main__':
    m=json.loads((base/'kit9/malha.json').read_text())
    args=[(x['caso'],delta,x['leituras'][-1]['geometria']) for x in m if x['escolha']!=[0,0] for delta in [-.001,.001]]
    with ProcessPoolExecutor(4) as pool:
        res=list(pool.map(caso,args))
    (base/'kit27/largura.json').write_text(json.dumps(res,indent=1)+'\n')
    for r in res:print(r['caso'],r['delta'],r['ok27'],r['ok9'],r['zoom'],r['erro_depois'])
