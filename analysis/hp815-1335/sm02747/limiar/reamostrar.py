"""Teste de sensibilidade com rasterização prévia, desfoque e controles de fronteira."""
from concurrent.futures import ProcessPoolExecutor
import limiar as l
import hashlib, sys, csv
from pathlib import Path
import numpy as np
import fitz
from scipy.ndimage import gaussian_filter

cantos = [0x424c9d,0x424d33,0x424e05,0x424e80]
for a in cantos:
    l.u.hook_add(l.UC_HOOK_CODE,l.trace,begin=a,end=a)

def render(pdf, fator):
    nome = Path('..')/l.R20 if pdf=='R20' else Path(l.R21) if pdf=='R21' else l.R22
    with fitz.open(nome) as doc:
        px = doc[0].get_pixmap(dpi=200*fator,colorspace=fitz.csGRAY,clip=fitz.Rect(2448,0,3024,576))
        a = np.frombuffer(px.samples_mv,'u1').reshape(1600,fator,1600,fator)
        return np.rint(a.mean(axis=(1,3))).astype('u1')

def entradas(pdf, fator):
    a=render(pdf, fator)
    if fator==1:
        assert np.array_equal(a,l.imagens[pdf])
    for s in range(0,13):
        z=np.rint(gaussian_filter(a.astype('f8'),s/4)).astype('u1') if s else a
        yield 'nominal',s/4,z
        yield 'anterior',s/4,(60+.52*z).astype('u1')
    if fator==1:
        for b,w in [(32,99),(32,100),(99,255),(100,255),(93,192),(94,192),
                    (83,255),(84,255),(99,224),(100,224)]:
            yield 'fronteira',0,l.transformar(a,'fronteira',b,w)

def rodar(params):
    pdf,fator=params
    resultado=[]
    for caso,sigma,z in entradas(pdf,fator):
        l.imagens[pdf+'t']=z
        v=l.executar((pdf+'t','nominal',None,None))
        v[0:2]=[pdf,caso]
        corte=l.r(l.o+0x1214)
        assert corte==100
        p=sum(hex(a) in l.events for a in cantos)
        assert (p==4)==(v[10]=='0x424111')
        qtd=''
        if p==4:
            matriz=np.frombuffer(l.u.mem_read(l.o+0x590,3200),'<i4').reshape(20,40)
            qtd=int((matriz<corte).sum())
        resultado.append(v+[fator*200,sigma,p,corte,qtd])
    return resultado

if __name__=='__main__':
    with open('reamostrar.csv','w') as arq, ProcessPoolExecutor(max_workers=2,initializer=l.carga) as pool:
        saida=csv.writer(arq,lineterminator='\n')
        saida.writerow('pdf caso preto branco T dupla_min dupla_x86 espessura_medida espessura_ok localizou pc versao arquivo flags Lw aw bw Lb ab bb V2 raster_ppi sigma_px cantos corte_dados celulas_pretas'.split())
        for bloco in pool.map(rodar,[(pdf,fator) for fator in [1,3,6] for pdf in ['R22','R20','R21']]):
            saida.writerows(bloco)
            arq.flush()
