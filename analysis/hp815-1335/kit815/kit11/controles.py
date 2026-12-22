"""Controles do teste 11 sem alterar os limites, o estado interno ou as instruções."""
from bancada import *
def executar(modo):
    with fitz.open(pdf) as doc: orig=pair(doc,d)
    geom=entrada['pp']['final']
    imagens=[]
    def render(sec,x,y):
        z=np.full_like(orig[sec],255) if modo=='branco' else project(orig[sec],geom,d,x,y)
        imagens.append([sec,x,y,hashlib.sha256(z.tobytes()).hexdigest()])
        return z
    v,t,c,q,log,porta,leituras=simulate(d,orig,render=render,feedback=modo!='sem_resposta_X',sem_vertical=modo=='sem_vertical')
    return modo,dict(ava=v,etapas=t,capturas=c,envios=q,log=log,porta=porta,leituras=leituras,quadros=imagens)
if __name__=='__main__':
    assert nome==''
    with ProcessPoolExecutor(3) as pool:
        out=dict(pool.map(executar,['sem_vertical','branco','sem_resposta_X']))
    Path('controles.json').write_text(json.dumps(out,indent=2)+'\n')
