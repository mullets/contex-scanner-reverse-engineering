"""Inclinação e resposta de B. Limite FF/01 e critério idênticos aos da rodada nominal."""
from todas11 import *
import numpy as np
def caso11(args):
    d,graus,modelo=args
    path,h=folhas['R24']
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==h
    with fitz.open(path) as doc:
        z=[rotate(a,graus,reshape=False,order=1,cval=255) for a in pair(doc,d)]
    def render(second,x,y):
        # Sem rotação residual das lentes e sem zoom. A aquisição de B parte sempre da imagem da folha.
        a=z[second]
        h,w=a.shape
        m=w//2
        b=a.copy()
        if x or y:
            b[:,m:]=a[np.clip(np.arange(h)-y,0,h-1)[:,None],np.clip(np.arange(m,w)-x,0,w-1)]
        return b
    t,c,q,log=simulate(d,z,0,0,min(modelo,2),4,render)
    pc,l,r,dy,av,ad,e,again=t[-1]
    ok=pc=='0x1ace' and '0x765d' not in log and l>=2 and r>=2 and abs(dy)<=1 and abs(e)<=.75 and not again
    return [d,graus,modelo,pc,len(t),l,r,dy,e,again,int(ok),str(c),str(q)]
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool,open('inclinacao11.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow('ppi angulo modelo pc tentativas A B erroY residuo repetir criterio capturas comandos'.split())
        for r in pool.map(caso11,[(d,a,m) for d in (200,300,400,421,600) for a in (-.15,.15,-.05,.05) for m in (0,3)]):
            w.writerow(r)
            f.flush()
