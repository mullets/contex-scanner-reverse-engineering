"""Compara as células do zigue-zague entre o TIFF e a prova impressa virtualmente.

Entradas: a referência TIFF ou seu mapa de tons e a prova PDF. A análise usa
apenas células limitadas por duas barras. A régua de cada célula é a distância
entre eixos das barras e a altura de cada barra. Os comprimentos relativos
são convertidos com os valores nominais de 5 e 25,4 mm.
"""
import argparse
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

import numpy as np
import pymupdf as fitz
from scipy.ndimage import label

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'testes'))
from geometria import abrir, trechos, maior

def barra(a,c,ppi):
    # Primeiro localizar as duas pontas da barra, depois ajustar o eixo.
    step=ppi/600
    i=round(c)
    r=round(5*step)
    window=a[:,i-r:i+r]
    y0,y1=maior(np.sum(window<138,1)>=3*step)
    im=window[y0:y1]
    yy=np.arange(len(im))+.5+y0
    mid=np.mean(yy)
    dark=im<138
    cx=dark@(np.arange(i-r,i+r)+.5)/np.maximum(1,dark.sum(1))
    sel=(dark.sum(1)>step*3)&(dark.sum(1)<=step*9)
    m,b=np.polyfit(yy[sel]-mid,cx[sel],1)
    return np.array((m,b,mid,y0,y1))


def regiao(a,ppi,name,limit=138):
    step=ppi/600
    bars=trechos((a<138).sum(0)>step*395)
    cc=bars.mean(1)
    rails=[barra(a,x,ppi) for x in cc]
    rows=[]
    for idx,(left,right) in enumerate(zip(rails,rails[1:]),1):
        # As barras são limiares da grade. A primeira célula completa mede x=5 a 10.
        b=(left+right)/2
        h=b[4]-b[3]
        if not (575<h/step<625):
            raise ValueError(f'Barra anormal em {idx}.')
        yy=np.arange(round(b[3]),round(b[4]))+.5
        xl=left[1]+left[0]*(yy-left[2])
        xr=right[1]+right[0]*(yy-right[2])
        x0=round(left[1]-7*step)
        x1=round(right[1]+7*step)
        if x0<0 or x1>a.shape[1]:
            continue
        px=np.arange(x0,x1)+.5
        pix=a[round(b[3]):round(b[4]),x0:x1]
        mask=pix<limit
        x=(px[None,:]-xl[:,None])/(xr-xl)[:,None]*5
        y=(yy-b[3])*25.4/h
        # Quanto da tinta fica sobre cada eixo? O lóbulo da barra é
        # separado do traço interno pela região sem tinta.
        valid=mask&(x>.20)&(x<4.80)
        n=valid.sum(1)
        sel=n>0
        ymid=y[sel]
        xmid=((valid*x).sum(1)/np.maximum(1,n))[sel]
        # Os centros das janelas são aproximados. Desprezam-se 0,4 mm
        # em cada ponta. Os tempos dos vértices vêm das interseções das
        # retas ajustadas, sem fixar previamente amplitude ou período.
        cuts=np.arange(0,25.1,25/6) if idx%2==0 else np.r_[0,np.arange(25/12,25,25/6),25]
        fit=[]
        allmask=np.zeros(len(ymid),bool)
        residual=[]
        for lo,hi in zip(cuts,cuts[1:]):
            k=(ymid>lo+.40)&(ymid<hi-.40)
            allmask|=k
            m,q=np.polyfit(ymid[k],xmid[k],1)
            fit.append((m,q))
            residual.extend(xmid[k]-(m*ymid[k]+q))
        mm,bb=np.transpose(fit)
        yr=-np.diff(bb)/np.diff(mm)
        xv=yr*mm[1:]+bb[1:]
        # A fase é a chegada ao primeiro extremo em colunas pares e à
        # primeira travessia da linha central nas ímpares.
        kvertex=np.arange(1,len(yr)+1)-(0.5 if idx%2 else 0.)
        passo,fase=np.polyfit(kvertex,yr,1)
        # Posição de cada travessia da linha imaginária x=2,5 mm.
        yc=(2.5-bb)/mm
        if idx%2:
            yc=yc[1:-1]
        kc=np.arange(1,len(yc)+1)-(0. if idx%2 else .5)
        esperado=fase+passo*kc
        perc=np.count_nonzero((xv>2.5)==(mm[:-1]>0))
        alterna=(mm[0]<0)==bool(idx%2) and np.all(mm[:-1]*mm[1:]<0)
        # Distância entre os lobos nos ápices, sem supor uma forma de junção.
        nearL=mask&(x<.20)
        nearR=mask&(x>4.80)
        a1=valid.argmax(1)
        a2=valid.shape[1]-1-valid[:,::-1].argmax(1)
        b1=valid.shape[1]-1-nearL[:,::-1].argmax(1)
        b2=nearR.argmax(1)
        good=sel & (nearL.sum(1)>0)&(nearR.sum(1)>0)&(y>.35)&(y<24.65)
        raw=np.minimum(a1-b1-1,b2-a2-1)[good]
        # Conectividade a 8 vizinhos das duas barras e da linha interna.
        labels,count=label(mask,np.ones((3,3),int))
        blobs=np.bincount(labels.ravel())
        largos=int(np.sum(blobs[1:]>step**2 * 100))
        larg=np.mean(n[sel][allmask])*5/np.mean(xr-xl)/np.sqrt(1+np.median(np.abs(mm))**2)
        barr=np.mean((nearL.sum(1)+nearR.sum(1))[good])*.5*5/np.mean(xr-xl)
        rows.append(dict(origem=name,celula=idx,paridade='impar' if idx%2 else 'par',
                         x_inicial_mm=5*idx,altura_barra_mm=h*25.4/ppi,
                         largura_barra_mm=barr,largura_interna_mm=larg,razao_larguras=larg/barr,
                         angulo_abs_graus=np.rad2deg(np.arctan(np.median(np.abs(mm)))),
                         semiamplitude_mm=(np.mean(xv[xv>2.5])-np.mean(xv[xv<2.5]))/2,
                         extremo_esq_mm=np.mean(xv[xv<2.5]),extremo_dir_mm=np.mean(xv[xv>2.5]),
                         inicio_x_estimado_mm=mm[0]*fase+bb[0],
                         fim_x_estimado_mm=mm[-1]*(fase+6*passo)+bb[-1],
                         inicio_y_mm=ymid[0],fim_y_mm=ymid[-1],
                         periodo_mm=2*passo,fase_y_mm=fase,altura_eixo_3_ciclos_mm=6*passo,
                         primeiro_vertice_y_mm=yr[0],ultimo_vertice_y_mm=yr[-1],
                         primeira_travessia_y_mm=yc[0],ultima_travessia_y_mm=yc[-1],
                         desvio_travessias_mm=np.median(yc-esperado),
                         max_abs_travessias_mm=np.max(np.abs(yc-esperado)),
                         travessias_interiores=len(yc),fase_alternada=int(alterna),
                         vertices_internos=perc,erro_rms_retas_mm=np.std(residual),
                         vao_minimo_mm=np.min(raw)*5/np.mean(xr-xl),
                         linhas_com_toque=np.sum(raw==0),componentes_grandes=largos,
                         falhas_internas=np.sum(~sel[(y>.35)&(y<24.65)])))
    return rows


def metric(rows):
    out={}
    for parity in ['par','impar']:
        r=[s for s in rows if s['paridade']==parity]
        vals={}
        for chave in list(r[0])[4:]:
            z=np.array([s[chave] for s in r],float)
            vals[chave]=[round(float(v),6) for v in np.percentile(z,[5,50,95])]
        out[parity]={'n':len(r),'p05_mediana_p95':vals}
    out.update(celulas=len(rows),quebras_de_fase=sum(int(r['fase_alternada']!=1) for r in rows),
               celulas_com_toque=sum(int(r['linhas_com_toque']>0) for r in rows),
               celulas_com_falha=sum(int(r['falhas_internas']>0) for r in rows),
               celulas_com_componentes_diferentes_de_3=sum(int(r['componentes_grandes']!=3) for r in rows))
    return out


def render(doc,ppi):
    clip=fitz.Rect(0,492*72/25.4,doc[0].rect.width,527*72/25.4)
    pix=doc[0].get_pixmap(colorspace=fitz.csGRAY,dpi=ppi,clip=clip,alpha=False)
    return np.frombuffer(pix.samples,'u1').reshape(pix.height,pix.width)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('referencia',type=Path)
    cli.add_argument('--limiar',type=int,default=138,choices=range(95,181),metavar='[95..180]',
                     help='Limiar para a análise de sensibilidade do traço interno e da largura das barras')
    cli.add_argument('--pdf',type=Path)
    cli.add_argument('--saida',type=Path,default=Path.cwd())
    args=cli.parse_args()
    pdf=args.pdf or sorted(ROOT.glob('CAMP_HD_Ultra_Full_Calibration_R*.pdf'))[-1]
    args.saida.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        ref=abrir(args.referencia,tmp)
        data=regiao(ref[int(492*600/25.4):int(527*600/25.4)],600,'TIFF600',args.limiar)
        del ref
    results={'pdf':pdf.name,'limiar':args.limiar,'TIFF600':metric(data)}
    with fitz.open(pdf) as doc:
        for ppi in [600,1200]:
            src='PDF'+str(ppi)
            rows=regiao(render(doc,ppi),ppi,src,args.limiar)
            results[src]=metric(rows)
            data.extend(rows)
    # Comparar por índice de célula. O TIFF inclui uma barra fora do recorte do PDF.
    ref={r['celula']:r for r in data if r['origem']=='TIFF600'}
    cols=['periodo_mm','fase_y_mm','altura_eixo_3_ciclos_mm','extremo_esq_mm','extremo_dir_mm',
          'primeiro_vertice_y_mm','ultimo_vertice_y_mm','primeira_travessia_y_mm',
          'ultima_travessia_y_mm','angulo_abs_graus','largura_barra_mm','largura_interna_mm','razao_larguras']
    for src in ['PDF600','PDF1200']:
        rr=[r for r in data if r['origem']==src and r['celula'] in ref]
        results[src]['n_pares_com_TIFF']=len(rr)
        results[src]['erro_absoluto_mediano_contra_TIFF']={
            col:round(float(np.median([abs(r[col]-ref[r['celula']][col]) for r in rr])),6)
            for col in cols}
    (args.saida/'zigue.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    with (args.saida/'zigue.csv').open('w',newline='',encoding='utf8') as fp:
        output=csv.DictWriter(fp,fieldnames=data[0].keys())
        output.writeheader()
        for r in data:
            output.writerow({k: round(float(v),6) if isinstance(v,(float,np.floating)) else v for k,v in r.items()})

if __name__=='__main__':
    main()
