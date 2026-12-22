"""Controles do teste 11 sem alterar os limites, o estado interno ou as instruções."""
from bancada import *
def executar(modo):
    from stitch import raster
    doc=fitz.open(pdf);orig=pair(doc,d);m=Janela()
    geom=entrada['pp']['final']
    imagens=[]
    def render(sec,x,y,delta):
        _,_,X,Y,W,H=m.janela(sec,delta)
        deslocada=[g.copy() for g in geom]
        deslocada[0][1]+=y*25.4/d
        z=np.full_like(orig[sec],255) if modo=='branco' else project(raster(doc,d,Y/1200,H/1200),deslocada,d,x,0)
        imagens.append([sec,x,y,hashlib.sha256(z.tobytes()).hexdigest(),m.contador,Y,delta])
        return z
    v,t,c,q,log,porta,leituras=simulate(d,orig,render=render,feedback=modo!='sem_resposta_X',sem_vertical=modo=='sem_vertical')
    return modo,dict(ava=v,etapas=t,capturas=c,envios=q,log=log,porta=porta,leituras=leituras,quadros=imagens)
if __name__=='__main__':
    assert nome==''
    with ProcessPoolExecutor(3) as pool:
        out=dict(pool.map(executar,['sem_vertical','branco','sem_resposta_X']))
    (saida/'controles.json').write_text(json.dumps(out,indent=2)+'\n')
