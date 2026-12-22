"""Estimador experimental de saltos em X e Y, 600 ppi, folha horizontal.
Entradas de teste: faixas vetoriais renderizadas ou TIFF de referência.
Examina apenas diferenças locais. Um salto não identifica sua causa física.
"""
import argparse
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from scipy.ndimage import shift, gaussian_filter, gaussian_filter1d
from scipy.signal import find_peaks
import pymupdf as fitz

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'testes'))
from geometria import abrir

S=600/25.4
PER=.3048*S

def faixas(a=None,pdf=None):
    def ler(y,half):
        m=round(y*S)
        if pdf is None:
            return a[m-half:m+half,:].copy()
        with fitz.open(pdf) as doc:
            clip=fitz.Rect(0, (m-half+.01)*72/600,doc[0].rect.width,(m+half-.01)*72/600)
            p=doc[0].get_pixmap(dpi=600,colorspace=fitz.csGRAY,clip=clip)
            return np.frombuffer(p.samples,dtype='u1').reshape(p.height,p.width)
    return ler(429,12),ler(463.3,46),ler(475.8,100)

def sinais(a,b):
    # O passo da trama é 7,2 px. A fase local é lida como posição da linha escura.
    carrier=np.exp(-2j*np.pi*np.arange(a.shape[1])/PER)
    signal=gaussian_filter1d((127.-a.mean(0))*carrier,4.)
    amp=np.abs(signal)
    x=-np.unwrap(np.angle(signal))*PER/(2*np.pi)
    # Centro de massa da linha separadora. Uma pré-busca horizontal evita incluir outras linhas.
    yy=np.arange(len(b))[:,None]
    mid=np.argmin(gaussian_filter1d(b.astype(float),9,axis=1),axis=0)
    peso=np.maximum(188.-b,0)*(np.abs(yy-mid[None,:])<10)
    y=(peso*yy).sum(0)/np.maximum(1,peso.sum(0))
    return x,y,amp,peso.sum(0)

def degraus(s):
    # Previsão linear por cada lado, sem usar os 20 pixels da vizinhança mais próxima.
    d=np.arange(10,90)+.5
    peso=1/len(d)-d.mean()*(d-d.mean())/((d-d.mean())**2).sum()
    filtro=np.r_[-peso[::-1],np.zeros(20),peso]
    return np.correlate(s,filtro,'same')

def saltos(a,b,c):
    x,y,amp,ink=sinais(a,b)
    xx,yy=degraus(x),degraus(y)
    # A diagonal x-y=constante muda em dx-dy. Projeção harmônica ao longo de y.
    # O passo horizontal de 2*sqrt(2) mm dá quase 67 pixels, contra 7,2 da trama.
    p=np.sqrt(8)*S
    omega=2*np.pi/p
    pesos=np.exp(1j*omega*np.arange(len(c)))
    v=np.einsum('i,ij->j',pesos,127.-c)/len(c)
    serie=v*np.exp(-1j*omega*np.arange(len(v)))
    med=-np.unwrap(np.angle(serie))/omega
    estimativa=degraus(med)+yy
    ajustado=xx+np.rint((estimativa-xx)/PER)*PER
    # A localização usa as séries anteriores ao arredondamento de ciclos.
    # Quando a diagonal sugere salto grande, procure o gradiente local dela.
    sm=gaussian_filter1d(med+y,2.)
    sinal=np.abs(sm-np.roll(sm,1))
    return ajustado,yy,amp,ink,xx,estimativa,np.abs(v),sinal

def relatorio(a,b,c):
    xx,yy,amp,ink,simples,diag,v,_=saltos(a,b,c)
    valid=(amp>20)&(ink>230)&(v>6)
    valid[:300]=False
    valid[-300:]=False
    norm=np.hypot(xx,yy)
    k=find_peaks(norm*valid,distance=240,height=.5)[0]
    v=sorted(k,key=lambda j:-norm[j])
    return dict(colunas_validas=int(valid.sum()),p99_abs_x_px=round(float(np.percentile(abs(xx[valid]),99)),4),
        p99_abs_y_px=round(float(np.percentile(abs(yy[valid]),99)),4),
        max_norma_px=round(float(norm[valid].max()),4),picos_acima_de_meio_pixel=len(k),
        primeiros_picos_por_amplitude=[dict(x_px=int(j),dx_px=round(float(xx[j]),3),dx_diagonais_px=round(float(diag[j]),3),dy_px=round(float(yy[j]),3)) for j in v[:10]])

def simular(fonte,padroes):
    a,b,c=padroes
    rng=np.random.default_rng(3650)
    linhas=[]
    grade=[(0,0)]+[(d,0) for d in (-27,-20,-14.4,-10,-7.2,-5,-4,-3,-2,-1,-.5,.5,1,2,3,4,5,7.2,10,14.4,20,27)]+[(0,d) for d in (-3,-1,-.5,.5,1,3)]+[(1,1),(-1,1),(2,-2),(-2,-2)]
    # Cinco posições conhecidas. Depois, validação cega em outros pontos com outra semente.
    fixas=np.round(np.linspace(2100,a.shape[1]-2300,5)).astype(int)
    casos=[(k,200,t,dx,dy) for k in fixas for t in ['limpo','desfoque_ruido'] for dx,dy in grade]
    teste=np.random.default_rng(6798016)
    for _ in range(120):
        k=int(teste.integers(450,a.shape[1]-450))
        j=int(teste.integers(110,291))
        dx,dy=np.round(teste.uniform([-25,-3],[25,3]),3)
        casos.append((k,j,'aleatorio',dx,dy))
    for k,n,ambiente,dx,dy in casos:
        base=[p[:,k-n:k-n+400].astype(float) for p in (a,b,c)]
        pro=[]
        for p in base:
            v=shift(p,(dy,dx),order=1,mode='nearest',prefilter=False)
            v[:,:n]=p[:,:n]
            if ambiente!='limpo':
                v=gaussian_filter(v,.85)+rng.normal(0,5.,v.shape)
            pro.append(np.clip(v,0,255))
        xx,yy,_,_,bruto,diag,_,sinal=saltos(*pro)
        forca=np.hypot(bruto,yy)
        i=95+int(np.argmax(forca[95:305]))
        j=95+int(np.argmax(sinal[95:305]))
        if sinal[j]>.54 and abs(diag[j])>3.2:
            i=j
        linhas.append(dict(fonte=fonte,corte_px=k,indice_na_janela=n,condicao=ambiente,dx_px=dx,dy_px=dy,
            trama_x_px=round(float(bruto[n]),5),diagonais_x_px=round(float(diag[n]),5),
            erro_so_trama_px=round(float(np.hypot(bruto[n]-dx,yy[n]-dy)),5),
            x_estimado_px=round(float(xx[n]),5),y_estimado_px=round(float(yy[n]),5),
            erro_vetorial_px=round(float(np.hypot(xx[n]-dx,yy[n]-dy)),5),
            pico_local_distancia_px=abs(i-n),
            erro_no_pico_px=round(float(np.hypot(xx[i]-dx,yy[i]-dy)),5),
            pico_local_norma_px=round(float(np.hypot(xx[i],yy[i])),5)))
    return linhas

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--tiff',type=Path)
    ap.add_argument('--saida',type=Path,default=HERE)
    ap.add_argument('--pdf',type=Path)
    args=ap.parse_args()
    pad={'PDF600':faixas(pdf=args.pdf or next(ROOT.glob('*Full_Calibration*.pdf')))}
    if args.tiff:
        with TemporaryDirectory() as t:
            im=abrir(args.tiff,t)
            pad['TIFF600']=faixas(a=im)
            del im
    out={'passo_nominal_px':round(PER,3),'fontes':{},'semente':3650,'semente_validacao':6798016}
    total=[]
    for fonte,data in pad.items():
        detalhes={'sem_injecao':relatorio(*data)}
        rows=simular(fonte,data)
        total.extend(rows)
        for tag,cond in [('sem_salto',lambda d:d['dx_px']==d['dy_px']==0),
                         ('ate_3px',lambda d:0<max(abs(d['dx_px']),abs(d['dy_px']))<=3),
                         ('acima_de_meio_periodo',lambda d:abs(d['dx_px'])>PER/2),
                         ('aleatorio',lambda d:True)]:
            sub=[r for r in rows if (r['condicao']=='aleatorio') == (tag=='aleatorio') and cond(r)]
            err=np.array([r['erro_vetorial_px'] for r in sub])
            detalhes[tag]=dict(n=len(sub),mediana_erro_px=round(float(np.median(err)),4),
              p95_erro_px=round(float(np.percentile(err,95)),4),maximo_erro_px=round(float(err.max()),4),
              so_trama_menor_025_px=int(sum(r['erro_so_trama_px']<.25 for r in sub)),erro_menor_025_px=int(sum(err<.25)),erro_no_pico_abaixo_025=int(sum(r['erro_no_pico_px']<.25 for r in sub)),
              pico_a_12px_ou_menos=int(sum(r['pico_local_distancia_px']<=12 for r in sub)))
        out['fontes'][fonte]=detalhes
    args.saida.mkdir(exist_ok=True,parents=True)
    (args.saida/'emendas.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    with (args.saida/'emendas.csv').open('w',newline='') as fp:
        writer=csv.DictWriter(fp,fieldnames=list(total[0]))
        writer.writeheader()
        writer.writerows(total)
    print(json.dumps(out,indent=2))

if __name__=='__main__':
    main()
