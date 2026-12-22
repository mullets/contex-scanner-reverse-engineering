"""Examina as duas faixas e o intervalo no TIFF 600 ppi de referência.

Uso na raiz do modelo: python inspecao/faixas.py referencia.tif prova.pdf
A leitura depende da libtiff e usa a rotina já distribuída em testes/carta.py.
"""
import argparse
import csv
from importlib.util import spec_from_file_location, module_from_spec
import json
from pathlib import Path
import re

import numpy as np
import pymupdf
from scipy.ndimage import gaussian_filter1d, median_filter

HERE = Path(__file__).resolve().parent
SX, TX = 23.669084, 6.59   # ajuste horizontal da régua no TIFF, px/mm e px
SY = 600/25.4
Y0 = 3456
WINDOWS = {
    'margem_anterior': (4480, 4660),
    'W': (4900, 6700),
    'intervalo': (6940, 7090),
    'B': (7350, 9150),
    'margem_posterior': (9420, 9620),
}


def load(tiff, root):
    # Instância local para definir a janela de leitura sem modificar o teste da carta.
    spec = spec_from_file_location('rotina_carta', root/'testes'/'carta.py')
    reader = module_from_spec(spec)
    spec.loader.exec_module(reader)
    reader.X0, reader.X1, reader.Y0, reader.Y1 = 0, 26322, Y0, 9750
    return reader.ler_tiff(tiff)


def check_pdf(path):
    with pymupdf.open(path) as pdf:
        h_page = float(pdf[0].rect.height)*25.4/72
        entries=re.findall(r'%CAMP_([WB])\s+/Lab8 cs ([0-9. -]+) scn\s+([0-9. -]+) re f',
                           pdf[0].read_contents().decode('latin1'))
        result={}
        for name,lab,rect in entries:
            x,y,w,h=map(float,rect.split())
            result[name]=dict(x_mm=x,y_mm=round(h_page-y-h,2),largura_mm=w,altura_mm=h,
                              Lab=list(map(float,lab.split())))
        if len(entries)!=2 or set(result)!={'W','B'}:
            raise ValueError('Retângulos Lab esperados ausentes ou duplicados.')
        result['intervalo_mm']=round(result['B']['y_mm']-result['W']['y_mm']-result['W']['altura_mm'],3)
        return result


def rnd(v):
    return np.round(np.asarray(v,dtype=float),4).tolist()


def bounds(v):
    return dict(zip(('min','mediana','max'),rnd(np.percentile(v,[0,50,100],axis=0))))


def tones(block):
    # Histogramas de cada canal e frequências das extremidades conjuntas.
    hist=np.zeros((3,256),np.int64)
    any_0=any_255=all_0=all_255=0
    for j in range(0,len(block),64):
        pixels=block[j:j+64].reshape(-1,3)
        for k in range(3):
            hist[k]+=np.bincount(pixels[:,k],minlength=256)
        lo=np.minimum(np.minimum(pixels[:,0],pixels[:,1]),pixels[:,2])
        hi=np.maximum(np.maximum(pixels[:,0],pixels[:,1]),pixels[:,2])
        any_0+=int(np.sum(lo==0))
        all_0+=int(np.sum(hi==0))
        any_255+=int(np.sum(hi==255))
        all_255+=int(np.sum(lo==255))
    n=block.shape[0]*block.shape[1]
    mean=hist@np.arange(256)/n
    sd=np.sqrt((hist*(np.arange(256)-mean[:,None])**2).sum(1)/n)
    med=np.argmax(np.cumsum(hist,axis=1)>=.5*n,axis=1)
    return dict(pixels=n,media_RGB=rnd(mean),desvio_RGB=rnd(sd),mediana_RGB=med.tolist(),
                pct_canal_0=rnd(100*hist[:,0]/n),pct_canal_255=rnd(100*hist[:,255]/n),
                pct_algum_0=rnd(any_0*100/n),pct_todos_0=rnd(all_0*100/n),
                pct_algum_255=rnd(any_255*100/n),pct_todos_255=rnd(all_255*100/n))


def streaks(block,x0,y0):
    # Cada posição é a média de uma coluna ou linha da faixa, com pesos RGB iguais.
    out={}
    for axis,tag in [(0,'colunas'),(1,'linhas')]:
        means=block.mean(axis=(axis,2))
        residual=means-median_filter(means,47,mode='reflect')
        out[tag]=dict(extremos_residuo=rnd([residual.min(),residual.max()]),
                      contraste_p95_p05=rnd(np.ptp(np.percentile(means,[5,95]))),
                      acima_2_niveis=int((abs(residual)>2).sum()))
        flagged=[]
        for i in np.flatnonzero(abs(residual)>2):
            line=block[:,i] if axis==0 else block[i]
            position=int(i)+(x0 if axis==0 else y0)
            flagged.append(dict(indice_px=position,media_RGB=rnd(line.mean(0)),
                                residuo=rnd(residual[i]),medias_5_setores=rnd([b.mean() for b in np.array_split(line,5)])))
        out[tag]['posicoes']=flagged
    return out


def centerline(v,low,high,sign):
    # Centro de transição subpixel pela primeira derivada suavizada.
    f=gaussian_filter1d(v[low-Y0:high-Y0],1.)
    g=sign*np.diff(f)
    p=int(g.argmax())
    idx=np.arange(max(p-3,0),min(p+4,len(g)))
    weights=np.maximum(g[idx],0)
    if weights.sum()<=0:
        raise ValueError('Borda ausente')
    return low+1+np.average(idx,weights=weights)


def stations(a):
    records=[]
    for pos in range(10,1101,10):
        x=round(TX+SX*pos)
        roi=a[:,x-95:x+95]
        # A transição de W aparece sobretudo em R e G. B é observável em todos os canais.
        m=roi.mean(1)
        white=m[:,:2].mean(1)
        dark=m.mean(1)
        w0=centerline(white,4700,4785,1)
        w1=centerline(white,6815,6910,-1)
        b0=centerline(dark,7140,7240,-1)
        b1=centerline(dark,9270,9370,1)
        item=dict(x_mm=pos,W_inicio_y_mm=w0/SY,W_altura_mm=(w1-w0)/SY,
                  intervalo_mm=(b0-w1)/SY,B_inicio_y_mm=b0/SY,B_altura_mm=(b1-b0)/SY)
        for name,(u,v) in WINDOWS.items():
            for channel,avg in zip('RGB',m[u-Y0:v-Y0].mean(0)):
                item[name+'_'+channel]=avg
        records.append({k:rnd(v) for k,v in item.items()})
    return records


def run(data,icc,args):
    pdf=check_pdf(args.pdf)
    report=dict(pdf=args.pdf.name,alvos=pdf,ICC_no_TIFF=icc)
    records=stations(data)
    report['estacoes']=len(records)
    report['resumo_estacoes']={k:bounds([r[k] for r in records]) for k in records[0] if k!='x_mm'}
    # Estima o limite visível à direita pela última transição do papel para o fundo.
    extent={}
    regions={}
    left,right=round(5*SX+TX),round(1100*SX+TX)
    for name,(u,v) in WINDOWS.items():
        block=data[u-Y0:v-Y0,left:right]
        regions[name]=dict(y_px=[u,v],x_px=[left,right],**tones(block))
        if name in ['W','B']:
            regions[name]['perfis']=streaks(block,left,u)
            limits=[]
            for start in range(u,v,100):
                profile=data[start-Y0:start-Y0+100,26150:26280].mean(axis=(0,2))
                j=np.argmax(np.diff(profile)*(1 if name=='B' else -1))
                limits.append(int(26150+j+1))
            extent[name]=dict(margem_direita_px=bounds(limits),
                              largura_aparente_mm_regua=rnd(np.median(limits)/SX),
                              largura_aparente_mm_600ppi=rnd(np.median(limits)/SY),
                              media_primeiras_10_colunas=rnd(data[u-Y0:v-Y0,:10].mean(axis=(0,1))))
    # Extremos entre estações, mantendo pesos iguais para os canais.
    for name in ('W','B'):
        q=[np.mean([r[name+'_'+k] for k in 'RGB']) for r in records]
        regions[name]['estacao_mais_baixa_mm']=records[np.argmin(q)]['x_mm']
        regions[name]['estacao_mais_alta_mm']=records[np.argmax(q)]['x_mm']
        regions[name]['variacao_media_entre_estacoes']=rnd(np.ptp(q))
    report['extensao']=extent
    report['zonas']=regions
    # Janelas centrais de 70 x 70 px, afastadas de bordas e separadores da carta.
    gs={}
    for i in range(24):
        x=round((48.5+i*6.5)*SY)
        y=round(161.00*SY)-Y0
        gs['GS'+str(i)]=tones(data[y-35:y+35,x-35:x+35])
    report['cinzas_RGB']={k:{f:v[f] for f in ['media_RGB','mediana_RGB','pct_todos_0']} for k,v in gs.items()}
    report['limite']='Leituras digitais da referência, sem conversão para Lab, densidade ou erro do scanner.'
    args.saida.mkdir(exist_ok=True,parents=True)
    with (args.saida/'faixas.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=records[0])
        w.writeheader()
        w.writerows(records)
    (args.saida/'faixas.json').write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:report[k] for k in ['pdf','ICC_no_TIFF','estacoes','extensao']},ensure_ascii=False))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('tiff',type=Path)
    cli.add_argument('pdf',type=Path)
    cli.add_argument('--raiz',type=Path,default=HERE.parent)
    cli.add_argument('--saida',type=Path,default=HERE)
    args=cli.parse_args()
    run(*load(args.tiff,args.raiz),args)
