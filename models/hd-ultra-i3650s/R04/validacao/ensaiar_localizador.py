"""Varredura do localizador sem fornecer ao leitor a posição do marcador."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path

import numpy as np
import pymupdf
from scipy import ndimage as ndi

from localizar import HERE, matrix, load, locate

SEED=180119


def render(page, dpi, clip=None):
    viewport = pymupdf.Rect(*(np.array(clip)*72/25.4)) if clip else None
    pix = page.get_pixmap(colorspace=pymupdf.csGRAY, dpi=dpi, clip=viewport)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height,pix.width)


def run(args):
    ref=matrix(args.raiz)
    rows=[]
    def case(group, parameter, img, expected, factor=1):
        r=locate(img,ref,factor)
        matched=r['estado']=='matriz_exata'
        rows.append(dict(ensaio=group,parametro=parameter,esperado=expected,
                         estado=r['estado'],diferentes=r.get('diferentes'),duvidosos=r.get('duvidosos'),
                         angulo_graus=r.get('angulo_graus'),contraste=r.get('contraste')))
        if (expected=='rejeitar' and matched) or (expected=='exato' and not matched):
            raise RuntimeError(rows[-1])
        return r

    report=dict(semente=SEED,tiff='nao executado')
    if args.tiff:
        full,k=load(args.tiff,True)
        report['tiff']=case('TIFF_inteiro',600,full,'exato',k)
    doc=pymupdf.open(args.pdf or next(args.raiz.glob('*Full_Calibration_R04.pdf')))
    page=doc[0]
    for dpi in (50,72,90):
        full=render(page,dpi)
        hit=case('PDF_inteiro_ppi',dpi,full,'exato')
        if dpi==72:
            report['pdf_72ppi']=hit
    full=render(page,72)
    for angle in (90,180,270):
        case('PDF_inteiro_graus',angle,np.rot90(full,angle//90),'exato')
    for angle in (-7,4,27):
        case('PDF_inteiro_graus',angle,ndi.rotate(full,angle,order=1,cval=255),'exato')
    # Só o gerador de cenários conhece a posição de recorte.
    marker=render(page,127,[940,49,1031,110])
    for angle in range(0,360,5):
        case('recorte_graus',angle,ndi.rotate(marker,angle,order=1,cval=255),'exato')
    for p in (3,10,20,25,40,60,80):
        rng=np.random.default_rng(SEED)
        for j in range(5):
            noisy=np.clip(marker+rng.normal(0,p,marker.shape),0,255).astype('uint8')
            case('ruido_sigma_'+str(j+1),p,noisy,'medir')
    for sig in (.25,.5,.75,1,1.5,2,2.5,3,4,5):
        case('desfoque_sigma_px',sig,ndi.gaussian_filter(marker,sig),'medir')
    for side in ['esquerda','direita','alto','baixo']:
        for cut in (.3,1,2,5,10):
            x0,y0,x1,y1 = 940.,49.,1031.,110.
            if side=='esquerda':
                x0=955.5+cut
            if side=='direita':
                x1=1015.5-cut
            if side=='alto':
                y0=64.5+cut
            if side=='baixo':
                y1=94.5-cut
            case('corte_'+side+'_mm',cut,render(page,127,[x0,y0,x1,y1]),'rejeitar')
    for pct in (35,50,65,75,85,95,100,105,115,125,150,190):
        case('escala_pct',pct,ndi.zoom(marker,pct/100,order=1),'medir')
    for name,im in [('negativo',255-marker), ('espelho',marker[:,::-1]),
                    ('duas_matrizes',np.hstack((marker,marker))),
                    ('sem_marcador',full[:,:2500]), ('branco',np.full_like(marker,255)),
                    ('preto',np.zeros_like(marker)), ('ruido',rng.integers(0,256,size=marker.shape,dtype='uint8'))]:
        case('negativo',name,im,'rejeitar')
    # A 127 ppi o marcador ocupa 300 × 150 pixels. As bordas
    # estão a 77,5 px do início nominal do recorte em ambos os eixos.
    # Substitui-se uma célula inteira no raster, nunca na referência.
    status=Counter()
    for row,col in np.ndindex(20,40):
        damaged=marker.copy()
        y0,y1=np.rint([77.5+row*7.5,77.5+(row+1)*7.5]).astype(int)
        x0,x1=np.rint([77.5+col*7.5,77.5+(col+1)*7.5]).astype(int)
        damaged[y0:y1,x0:x1]=255 if ref[row,col] else 0
        result=case('modulo_invertido',row*40+col+1,damaged,'rejeitar')
        status[result['estado']]+=1
    report['inversoes_800']=dict(status)
    for group in ('exato','rejeitar','medir'):
        report[group]=dict(Counter(r['estado'] for r in rows if r['esperado']==group))
    report['total']=len(rows)
    args.saida.mkdir(parents=True,exist_ok=True)
    with (args.saida/'localizador.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    s=json.dumps(report,ensure_ascii=False,indent=2)
    (args.saida/'localizador.json').write_text(s+'\n',encoding='utf-8')
    print(s)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--raiz',type=Path,default=HERE.parent)
    cli.add_argument('--saida',type=Path,default=HERE)
    cli.add_argument('--pdf',type=Path)
    cli.add_argument('--tiff',type=Path)
    run(cli.parse_args())
