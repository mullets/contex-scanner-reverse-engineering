"""Resposta contínua da faixa central da 815-02-R01 em toda a largura de A e B."""
import hashlib,re
from functools import lru_cache
from pathlib import Path
import fitz,numpy as np
from scipy.special import ndtr
R01=Path(__file__).resolve().parent.parent/'kit'/'815-02-R01.pdf'
M=2.834646*25.4/72
CAM=[(16.56730836,9579.22817,676,9713),(16.55610423,1102.26766,965,10002)]
@lru_cache(maxsize=4)
def validar(path=R01):
    path=Path(path)
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='9370bae3278530d16a505a23ba07cedc1528ac2d78bc2063bb85c65a0badc9ff'
    with fitz.open(path) as doc:
        p=doc[0]
        assert len(doc)==1 and p.rect.width==3024 and abs(p.rect.height*25.4/72-240)<.001
        stream=p.read_contents()
        assert b'2.834646 0 0 2.834646 1512 0 cm' in stream
        xs=re.findall(rb'([-\d.]+) 94 \.15 52 re',stream)
        assert len(xs)==3480 and np.allclose(np.array(xs,float),np.arange(-1740,1740)*.3,rtol=0,atol=1e-9)
        assert not p.get_images() and not p.get_xobjects()
        bars,=[v for v in p.get_drawings() if v['rect'].y0<145*72/25.4 and v['rect'].y1>95*72/25.4]
        assert len(bars['items'])==3480 and bars['fill']==(0.,0.,0.)
        assert all(r[3]<95*72/25.4 or r[1]>145*72/25.4 for r in p.get_text('blocks'))
    return True

def xy(i,vetor):
    dx,dy,t,z,sigma=vetor
    k,b,l,h=CAM[i]
    axis=((l+h)/2-b)/k
    local=((np.arange(10680)-b)/k-axis)/z
    return axis+local+dx,dy+t*local/205

def resposta(x,sigma,escala=1.):
    """Refletância 0 a 1. x em mm relativos ao centro, σ em mm após impressão."""
    assert .99<=escala<=1.01 and .01<=sigma<=.15
    pitch=.3*escala*M
    j=np.floor(x/pitch)
    black=np.zeros_like(x,dtype=float)
    n=int(np.ceil(9*sigma/pitch))
    for off in range(-n,n+1):
        ix=j+off
        rel=x-ix*pitch
        black+=(ndtr((pitch/2-rel)/sigma)-ndtr(-rel/sigma))*((ix>=-1740)&(ix<1740))
    return np.clip(1-black,0,1)

@lru_cache(256)
def _canal(i,vetor,delta,escala):
    sigma=vetor[4]
    x,y=xy(i,vetor)
    assert np.max(np.abs(y))+9*sigma<25
    h=resposta(x-delta,sigma,escala)
    return np.rint(45+150*h).astype('u1')

def perfil(geo,delta=0.,escala=1.,pdf=R01):
    """Mesmos vetores do kit9. delta > 0 desloca a folha à direita."""
    validar(pdf)
    return np.concatenate([_canal(i,tuple(cam),delta,escala) for i,cam in enumerate(geo)])

def rgb(geo,delta=0.,escala=1.,pdf=R01):
    """Entrada RGB do 27, antes da máscara usada no teste 9."""
    return np.repeat(perfil(geo,delta,escala,pdf)[:,None],3,axis=1)

def linha(geo,delta=0.,escala=1.,pdf=R01):
    """Mesmos vetores e máscaras do kit9, perfil de 21.360 bytes."""
    t=perfil(geo,delta,escala,pdf)
    t[:676]=0
    t[9714:11646]=0
    t[20684:]=0
    return t
