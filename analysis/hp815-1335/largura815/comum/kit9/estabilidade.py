"""Releituras do 9 com posição, escala e desfoque perturbados em cópias."""
from pathlib import Path
import csv,json,sys,os,hashlib
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
base=Path(__file__).resolve().parent.parent
os.chdir(base/'kit9')
sys.path.insert(0,str(base))
import vetorial,original as d
def tarefa(grupo):
    g=json.loads((base/'kit27'/('direto'+grupo[:3]+'.json')).read_text())[grupo[3:]]
    rows=[]
    def leitura(serie,pair,desl=0.,esc=1.,init=True,extra=''):
        sinal=vetorial.projecao(pair,desl,esc)
        ret,_,dados=d.focus(sinal,init)
        assert ret==1 and len(dados)==3
        a={k:(round(v,9),m) for k,v,m in dados}
        v=[d.get(d.o+off) for off in (64,88)]
        rows.append([grupo,serie,desl,esc,pair[0][4],pair[1][4],*v,*a['A'],*a['B'],*a['AB'],int(all(m=='OK' for k,(x,m) in a.items())),extra,hashlib.sha256(sinal.tobytes()).hexdigest()])
    for s,f in [('antes','pos27'),('depois','final')]:
        if s=='antes' and g[f]==g['final']:continue
        for mm in range(-30,31,5):
            for a in [-1000,-500,0,500,1000]:
                leitura(s,g[f],mm/1000,1+a/1000000)
    for lado in [0,1]:
        for i in [1,2,3,4,5,6,7,8,9,10,11,12]:
            p=deepcopy(g['final'])
            p[lado][4]=round(p[lado][4]+.001*i,9)
            leitura('desfoque_'+'AB'[lado],p,extra=i)
    # A mesma sessão recebe a troca de sinal e vinte releituras sem limpar o histórico.
    for i in range(30):leitura('continuo',g['pos27' if i<10 else 'final'],init=i==0,extra=i+1)
    d.verify()
    return rows
if __name__=='__main__':
    with ProcessPoolExecutor(4)as pool, Path('estabilidade.csv').open('w')as arq:
        w=csv.writer(arq,lineterminator='\n')
        w.writerow('grupo serie x_mm escala sigmaA sigmaB borda_A borda_B valor_A A valor_B B valor_AB AB passa indice sha'.split())
        for res in pool.map(tarefa,[s+k for s in ['050','100']for k in ('pp','pn','np','nn')]):
            w.writerows(res)
            print(res[0][0],[(s,len([r for r in res if r[1]==s]),sum(r[14] for r in res if r[1]==s))for s in ('antes','depois','continuo')],flush=True)
