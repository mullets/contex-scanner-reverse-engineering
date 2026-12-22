"""Teste de rasterização de faixas em tamanho real, com e sem rotação.
Requer pymupdf, pypdf, pypdfium2, numpy, Pillow, pdftoppm e gs.
Os PDF de origem não são modificados. Os setores são exclusivamente de teste.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from argparse import ArgumentParser
import json
import csv
import subprocess
import numpy as np
import pymupdf as fitz
import pypdfium2 as pdfium
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
PASSO=.3048
N=3625
# Centro de uma lacuna, para não contar duas vezes uma linha na divisão.
LIMITE=(1812-.25)*PASSO
RES=(300,360,600,720,1200,1440)

def faixa(src,dest,giro,inicio,fim):
    wr=PdfWriter()
    page=wr.add_page(PdfReader(src).pages[0])
    esperada=(609.6,1145) if giro else (1105,593)
    if np.max(abs(np.array([page.mediabox.width,page.mediabox.height],float)*25.4/72-esperada))>.01:
        raise ValueError('Formato de página incorreto')
    # PDF em mm, origem inferior esquerda. No plotter X = 8,3 + Y a
    # partir do topo da prova original. Y = 20 + X original.
    box=(434.3,20+inicio,438.3,20+fim) if giro else (inicio,593-430,fim,593-426)
    page.mediabox=RectangleObject([c*72/25.4 for c in box])
    page.cropbox=page.mediabox
    wr.write(dest)

def render(pdf,ppi):
    with fitz.open(pdf) as doc:
        pix=doc[0].get_pixmap(dpi=ppi,colorspace=fitz.csGRAY,alpha=False)
        yield 'MuPDF',np.frombuffer(pix.samples_mv,'u1').reshape(pix.height,pix.width)
        del pix
    with pdfium.PdfDocument(pdf) as doc:
        b=doc[0].render(scale=ppi/72,grayscale=True)
        yield 'PDFium',b.to_numpy().squeeze()
        b.close()
    pgm=pdf.with_suffix('.pgm')
    for engine,cmd in [
        ('Poppler',['pdftoppm','-singlefile','-gray','-r',str(ppi),str(pdf),str(pdf.with_suffix(''))]),
        ('Ghostscript',['gs','-q','-dSAFER','-dBATCH','-dNOPAUSE','-dPDFSTOPONERROR','-sDEVICE=pgmraw',
                        f'-sOutputFile={pgm}',f'-r{ppi}',str(pdf)])]:
        subprocess.run(cmd,check=True,capture_output=True)
        with Image.open(pgm) as img:
            yield engine,np.asarray(img)
        pgm.unlink()


def medir(pix,ppi,giro,inicio,fim,alvo):
    img=pix[::-1,:].T if giro else pix
    hh,ww=img.shape
    scale=ppi/25.4
    if abs(hh-4*scale)>1.1 or abs(ww-(fim-inicio)*scale)>1.1:
        raise ValueError(f'Dimensão inesperada da faixa {hh} x {ww}')
    # Evitar as bordas rasterizadas da janela.
    dados={'extensao_px':ww,'espessura_faixa_px':hh,'esperadas':alvo}
    amostra=img[hh//2]
    for corte in [96,128,160]:
        mask=(img[hh//4:3*hh//4]<corte)
        counts=mask[:,0].astype(int)+np.sum(mask[:,1:]&~mask[:,:-1],axis=1)
        dados['min_'+str(corte)]=int(np.min(counts))
        dados['max_'+str(corte)]=int(np.max(counts))
    bit=amostra<128
    spans=np.flatnonzero(np.diff(np.r_[False,bit,False])).reshape(-1,2)
    dados['contagem']=len(spans)
    dados['cobertura_pct']=round(float(100*np.mean(bit)),4)
    dados['inicio_mm']=round(float(inicio+spans[0,0]/scale),4) if len(spans) else None
    dados['fim_mm']=round(float(inicio+spans[-1,1]/scale),4) if len(spans) else None
    dados['integra_128']=dados['min_128']==dados['max_128']==alvo
    dados['integra_3_limiares']=all(dados[f'{tipo}_{n}']==alvo for tipo in ('min','max') for n in (96,128,160))
    return dados


def run(base,plotter,saida):
    rows=[]
    with TemporaryDirectory() as temp:
        for giro,src in [(0,base),(90,plotter)]:
            for setor,i,f,n in [('inteiro',0,1105,N),('A',0,LIMITE,1812),('B',LIMITE,1105,N-1812)]:
                pdf=Path(temp)/f'g{giro}_{setor}.pdf'
                faixa(src,pdf,giro,i,f)
                for ppi in RES:
                    for engine,pix in render(pdf,ppi):
                        row=dict(giro=giro,setor=setor,ppi=ppi,motor=engine,**medir(pix,ppi,giro,i,f,n))
                        rows.append(row)
                        if not row['integra_128']:
                            print(giro,setor,ppi,engine,row['contagem'],row['inicio_mm'],row['fim_mm'],flush=True)
                        del pix
    saida.mkdir(exist_ok=True,parents=True)
    with (saida/'rip.csv').open('w',encoding='utf8',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    resumo={'arquivos':[base.name,plotter.name],'largura_faixa_mm':4,'trama_esperada':N,
            'divisao_mm':round(LIMITE,5),'total':len(rows),'integros_128':sum(r['integra_128'] for r in rows),
            'integros_3_limiares':sum(r['integra_3_limiares'] for r in rows),'comparacao':[]}
    for engine in sorted({r['motor'] for r in rows}):
        for giro in [0,90]:
            for ppi in RES:
                z=[r for r in rows if r['motor']==engine and r['giro']==giro and r['ppi']==ppi]
                inteiro,a,b=z
                resumo['comparacao'].append(dict(motor=engine,giro=giro,ppi=ppi,
                    inteiro=inteiro['contagem'],soma_setores=a['contagem']+b['contagem'],
                    inteiro_integro_128=inteiro['integra_128'],setores_integros_128=a['integra_128'] and b['integra_128'],
                    cobertura_pct=inteiro['cobertura_pct']))
    (saida/'rip.json').write_text(json.dumps(resumo,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('Completos',resumo['integros_128'],'de',len(rows))


if __name__=='__main__':
    c=ArgumentParser(description=__doc__)
    c.add_argument('--pdf',type=Path)
    c.add_argument('--plotter',type=Path)
    c.add_argument('--saida',type=Path,default=Path.cwd())
    opt=c.parse_args()
    run(opt.pdf or next(ROOT.glob('*Full_Calibration*.pdf')),
        opt.plotter or next((ROOT/'inspecao').glob('*Plotter*.pdf')),opt.saida)
