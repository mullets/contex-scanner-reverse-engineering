"""Ajuste da câmera A no 27 do SCANtest 02885, com passos de foco variáveis."""
import csv,hashlib,json,os,sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'replica'))
import bancada as b
class Montagem(b.Numerada):
    def turn(self):
        self.b=max(.05,round(self.b-self.passo,6))
        self.moves.append([self.x,self.y,self.t,self.z,self.b])
        self.serie.append([self.x,self.y,self.t,self.z,self.b])
        return self.focus()
def one(c):
    n,dx,dy,t,other,step,sigma=c
    pair=[[dx,dy,t,1,sigma],[other*.3,other*.5,other*.6,1,.10]]
    ben=Montagem(pair,0,True)
    ben.troca=ben.branca=False
    ben.passo=step
    ben.serie=[]
    imagem=ben.capture()
    guia=b.np.full_like(imagem,195)
    foco=ben.focus()
    pads={14:guia,40:guia,15:foco,42:foco,43:foco,44:foco,45:foco}
    r=b.registrar(n,0,imagem,ben,True,pads,False)
    sig=hashlib.sha256(json.dumps(r['signals'],separators=(',',':')).encode()).hexdigest()
    trace=[z for z in r['logs'] if z[0] in ('focus','focus_next','verdict','fine','coarse')]
    print(n,ben.serie,trace,sig,flush=True)
    return c,r['steps'],trace,sig,ben.serie,b.norm(pair)[0]
def casos():
    for n,x,y in [('pp',1,1),('pn',1,-1),('np',-1,1),('nn',-1,-1)]:
        yield n,x*.30,x*.50,x*.60,y,.01,.1
    for name,i in [('dx',.30),('dy',.50),('t',.60)]:
        for v in (0,-i):
            d=dict(dx=.30,dy=.50,t=.60);d[name]=v
            yield name+str(v),*d.values(),1,.01,.1
    yield 'centrada',0,0,0,1,.01,.1
    for s in (.005,.008,.012,.015,.020,.025):
        yield 'passo'+str(s),.30,.50,.60,1,s,.10
    for v in (.06,.07,.08,.09,.104,.105,.11,.12):
        yield 'inicio'+str(v),.30,.50,.60,1,.01,v
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        with (here/'dados.tmp').open('w') as f:
            for z in pool.map(one,casos()):
                print(json.dumps(z,default=float),file=f,flush=True)
