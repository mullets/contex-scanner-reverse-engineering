"""Reproduz os pixels vistos pela junção para cada estado das duas câmeras."""
from comparar import *
from functools import lru_cache
from scipy.ndimage import affine_transform,gaussian_filter

# Mesma transformação de kit11/cadeia11.py, sem importar os binários.
def projetar(a,g,x,y):
    h,w=a.shape
    out=np.empty_like(a)
    params=((16.56730836,9579.22817,676,9713),(16.55610423,1102.26766,965,10002))
    for i,(k,b,l,r) in enumerate(params):
        dx,dy,t,z,sigma=g[i]
        if i==0:dy+=y*25.4/424
        eixo=((l+r)/2-b)/k
        col=w*i//2
        xc=(col+.5-w/2)*25.4/424-eixo
        oy=(dy+t*xc/z/205)*424/25.4
        ox=(eixo+xc/z+dx)*424/25.4+w/2-.5
        if i:
            oy-=t*x/205/z
            ox-=x/z
        linhas=gaussian_filter(a.astype('f'),sigma*424/25.4)
        out[:,col:col+w//2]=affine_transform(linhas,[[1,t/205/z],[0,1/z]],offset=(oy,ox),output_shape=(h,w//2),order=1,mode='nearest').round().astype('u1')
    return out

if __name__=='__main__':
    en=list(folhas())[-1][2]
    gs={}
    for serie in ('050','100'):
        arq=raiz/f'comum/kit27/direto{serie}.json'
        gs[serie]={k:tuple(map(tuple,v['final']))for k,v in json.loads(arq.read_text()).items()}
    with fitz.open(en) as doc:
        @lru_cache(20)
        def fonte(sec,Y):
            return raster(doc,424,Y/1200,2.5 if sec else 4)
        @lru_cache(500)
        def gerar(sec,Y,g,x,y):
            return sha(projetar(fonte(sec,Y),g,x,y))
        reg=[]
        for via,s,k,f,n,(sec,x,y,h,c,Y,delta,q) in trilhas():
            eh=gerar(sec,Y,gs[s][k],x,y)
            assert h==eh,(via,s,k,f,n,Y,h,eh)
            reg.append(dict(via=via,serie=s,caso=k,fase=f,indice=n,segunda=sec,x=x,y=y,contador=c,y_1200=Y,pt=h,en=eh))
        salvar('projecoes.csv',reg)
        print('Quadros coincidentes',len(reg),'combinações distintas',gerar.cache_info().misses)
