"""Integral das barras da faixa central da R01, antes da quantização do CCD."""
from pathlib import Path
from functools import lru_cache
import numpy as np, fitz, re, hashlib
from scipy.special import ndtr
pdf=Path(__file__).resolve().parent/'kit/815-02-R01.pdf'
assert hashlib.sha256(pdf.read_bytes()).hexdigest()=='9370bae3278530d16a505a23ba07cedc1528ac2d78bc2063bb85c65a0badc9ff'
with fitz.open(pdf) as doc:
    stream=doc[0].read_contents()
    assert abs(doc[0].rect.width/2-1512)<1e-6
    assert b'2.834646 0 0 2.834646 1512 0 cm' in stream
    # Há só um grupo de tinta na região da leitura.
    v,=[v for v in doc[0].get_drawings() if v['rect'].y0<340<v['rect'].y1]
    assert len(v['items'])==3480 and v['fill']==(0,0,0) and v['fill_opacity']==1
    xx=np.array([float(x) for x in re.findall(rb'([-0-9.]+) 94 \.15 52 re',stream)])
    assert len(xx)==3480 and np.max(abs(xx-np.arange(-1740,1740)*.3))<1e-8
coef=2.834646*25.4/72
@lru_cache(1000)
def linha(i,vetor,delta=0.0,escala=1.0):
    dx,dy,incl,z,sigma=vetor
    k,b,l,h=[(16.56730836,9579.22817,676,9713),(16.55610423,1102.26766,965,10002)][i]
    eixo=((l+h)/2-b)/k
    local=((np.arange(10680)-b)/k-eixo)/z
    x=eixo+local+dx-delta
    assert max(abs(dy+incl*local/205))+9*sigma<25*escala and 0<sigma<.25
    passo=.30*escala*coef
    pos=np.floor(x/passo)
    soma=np.zeros_like(x)
    # Soma P(barra esquerda < X < barra direita), caudas além de nove sigmas.
    raio=1+int(np.ceil(9*sigma/passo))
    for j in range(-raio,raio+1):
        barra=pos+j
        a=(barra*passo-x)/sigma
        soma+=(ndtr(a+passo/(2*sigma))-ndtr(a))*((barra>=-1740)&(barra<1740))
    return 1-soma
def projecao(pair,delta=0.0,escala=1.0,mascara=True):
    a=np.rint(45+150*np.concatenate([linha(i,tuple(cam),delta,escala) for i,cam in enumerate(pair)])).astype('u1')
    if mascara:a[:676]=a[9714:11646]=a[20684:]=0
    return a
def cor(pair):
    return np.repeat(projecao(pair,mascara=False)[:,None],3,axis=1)
