"""Simulação da captura em uma janela central. A imagem de entrada é o PDF.
Sem ajustes, interpolação, comandos de equipamento ou alteração do PDF.
"""
import argparse
import csv
import json
from pathlib import Path
import tempfile

import numpy as np
import pymupdf as fitz
from PIL import Image
from localizar import HERE, matrix, load, locate

ROOT=HERE.parent

def simular(pdf, teste_tiff=False):
    with (ROOT/'dados/posicoes.csv').open() as f:
        campos=np.array([r[1:] for r in list(csv.reader(f))[1:]],float)
    ref=matrix(ROOT)
    resultados=[]
    with fitz.open(pdf) as doc, tempfile.TemporaryDirectory() as tmp:
        for dpi in (150,300,600):
            pix=doc[0].get_pixmap(dpi=dpi,colorspace=fitz.csGRAY,alpha=False)
            a=np.frombuffer(pix.samples_mv,'u1').reshape(pix.height,pix.width)
            h,w=a.shape
            r=np.round(campos[:,:2]*dpi/25.4).astype(int)
            tons=a[r[:,1],r[:,0]]
            for giro in [0,90,180,270]:
                b=np.rot90(a,-giro//90)
                linhas,colunas=b.shape
                largura=914
                s=dpi/25.4
                ini=max(0,int(round((colunas-largura*s)/2)))
                fim=min(colunas,ini+round(largura*s))
                c=b[:,ini:fim]
                x,y=r.T
                u,v={0:(x,y),90:(h-1-y,x),180:(w-1-x,h-1-y),270:(y,w-1-x)}[giro]
                margem=campos[:,2+(giro//90)%2]*s/2
                dentro=(u-margem>=ini)&(u+margem<fim)
                assert np.array_equal(c[v[dentro],u[dentro]-ini],tons[dentro])
                if teste_tiff and giro==90 and dpi==600:
                    # Fluxo de entrada de uma prova TIFF grande produzida pelo teste.
                    path=Path(tmp)/'prova.tif'
                    Image.fromarray(np.ascontiguousarray(c)).save(path,format='TIFF',dpi=(dpi,dpi))
                    plane,k=load(path,proof=True)
                else:
                    k=int(np.ceil(max(c.shape)/4000))
                    plane=np.asarray(Image.fromarray(np.ascontiguousarray(c)).reduce(k))
                z=locate(plane,ref,k)
                linha=dict(ppi=dpi,giro_horario=giro,janela_mm=largura,
                           capturado_px=[c.shape[1],c.shape[0]],campos_completos=int(sum(dentro)),
                           marcador=z['estado'],diferentes=z.get('diferentes'),incertos=z.get('duvidosos'))
                resultados.append(linha)
                assert sum(dentro)==(288 if giro in [90,270] else 196)
                assert (z['estado']=='matriz_exata') == (giro in [90,270])
                del b,c
            del a,pix
    return resultados

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--pdf',type=Path)
    cli.add_argument('--saida',type=Path,default=HERE)
    cli.add_argument('--teste-tiff',action='store_true')
    args=cli.parse_args()
    dados=simular(args.pdf or next(ROOT.glob('*Full_Calibration*.pdf')),args.teste_tiff)
    args.saida.mkdir(parents=True,exist_ok=True)
    (args.saida/'janela.json').write_text(json.dumps(dados,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print([(r['ppi'],r['giro_horario'],r['campos_completos'],r['marcador']) for r in dados])
