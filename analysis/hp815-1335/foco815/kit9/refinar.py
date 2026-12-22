"""Operador virtual. Só acessa a leitura da DLL para escolher o próximo passo."""
import os,sys,csv,json,math,hashlib
from copy import deepcopy
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
raiz=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(raiz));os.chdir(raiz/'kit9')
import original as dll,vetorial
class Optica:
    # Curva simétrica em torno da melhor posição. Mesma base de 0,050 mm do modelo M01.
    # O desfoque em quadratura é efetivo, não uma distância de deslocamento de lente.
    def __init__(self,geo,lado=1,deriva=0,piso=.050):
        self.base=deepcopy(geo);self.piso=piso
        self.latente=[lado*math.sqrt(max(0,v[4]**2-piso**2)) for v in geo]
        self.deriva=deriva
    def mover(self,passos):
        g=deepcopy(self.base)
        for i,q in enumerate(passos):
            if q:
                g[i][4]=round(math.hypot(self.piso,self.latente[i]+.010*q),9)
                g[i][3]=round(g[i][3]+self.deriva*q,9)
        return g
def malha(ler):
    # Sem conhecer a posição ótima, escolhe o lado fraco e compara os dois sentidos.
    # Proíbe ganhar simetria pelo simples enfraquecimento do canal de maior contraste.
    zero=[0,0]
    a=ler(zero,'entrada')
    if min(a['bordas'])<=0:return zero
    if a['ok'] and a['AB']>=.90:return zero
    i=int(a['bordas'][1]<a['bordas'][0])
    if a['bordas'][0]==a['bordas'][1]:return zero
    def score(d):
        if d['bordas'][1-i]!=a['bordas'][1-i] or d['bordas'][i]<a['bordas'][i]:return (-1,-1)
        return (d['bordas'][i],d['AB'])
    bons=[(score(a),0)]
    def tentar(q):
        t=[0,0];t[i]=q
        return score(ler(t,'sonda'))
    for q in [-1,1]:bons.append((tentar(q),q))
    val,q=max(bons,key=lambda x:x[0])
    if q:
        sentido=q
        while abs(q)<8:
            p=q+sentido
            r=tentar(p)
            if r<=val:break
            q,val=p,r
    z=[0,0];z[i]=q
    return z
def tarefa(arg):
    origem,s,k,lado,deriva,piso=arg
    dados=json.loads((raiz/origem/('direto'+s+'.json')).read_text())[k]
    assert dados['ok']
    g=dados['final']
    opt=Optica(g,lado,deriva,piso)
    trilha=[]
    def ler(q,fase):
        v=opt.mover(q)
        sinal=vetorial.projecao(v)
        ab=[]
        for j in range(10):
            ret,bordas,avisos=dll.focus(sinal,not trilha and j==0)
            assert ret==1 and len(avisos)==3
            d={k:(float(v),msg) for k,v,msg in avisos}
            ab.append(round(d['AB'][0],10))
        dll.verify()
        z=dict(fase=fase,passos=q,geometria=v,historico_AB=ab,A=d['A'][0],B=d['B'][0],AB=d['AB'][0],ok=all(m=='OK' for _,m in d.values()),veredictos=[d[n][1] for n in ('A','B','AB')],bordas=[dll.get(dll.o+j) for j in [0x40,0x58]],sha=hashlib.sha256(sinal.tobytes()).hexdigest())
        assert abs(z['AB']-min(z['bordas'])/max(z['bordas']))<1e-10
        trilha.append(z)
        return z
    escolha=malha(ler)
    fim=ler(escolha,'conferencia')
    print(origem,s,k,lado,deriva,piso,trilha[0]['bordas'],escolha,fim['bordas'],fim['AB'],fim['ok'],flush=True)
    return dict(serie=s,caso=k,origem=origem,lado=lado,deriva=deriva,piso=piso,leituras=trilha,escolha=escolha,aceito=fim['ok'] and fim['AB']>=.90)
def rodar(args,nome):
    with ProcessPoolExecutor(4) as pool:
        dados=list(pool.map(tarefa,args))
    Path(nome+'.json').write_text(json.dumps(dados,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':
    rodar([('primeiro',s,k,1,0,.050) for s in ('050','100') for k in ('pp','pn','np','nn')],'malha')
    rodar([('replica','100',k,sg,0,.050) for k in ('pp','pn') for sg in [1,-1]],'recuperar')

