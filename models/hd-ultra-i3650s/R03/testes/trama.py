"""Verificação da faixa reticulada a partir da página digital. Sem reamostragem."""
import json
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
from motores import ROOT, render

def run(root,output):
    file,=root.glob('*Full_Calibration*.pdf')
    out=[]
    with TemporaryDirectory() as tmp:
        folder=Path(tmp)
        pdf=folder/'faixa.pdf'
        wr=PdfWriter()
        p=wr.add_page(PdfReader(file).pages[0])
        p.mediabox=RectangleObject([0,(593-430)*72/25.4,1105*72/25.4,(593-426)*72/25.4])
        p.cropbox=p.mediabox
        wr.write(pdf)
        svg=file.with_suffix('.svg').read_text(encoding='utf-8')
        svg=svg.replace('height="593mm" viewBox="0 0 1105 593"', 'height="4mm" viewBox="0 426 1105 4"')
        if 'viewBox="0 426 1105 4"' not in svg:
            raise ValueError('Faixa de recorte SVG inválida.')
        pdf.with_suffix('.svg').write_text(svg,encoding='utf-8')
        for dpi in [200,300,400,508,600,1200]:
            for engine,pix in render(pdf,dpi,folder):
                h,w=pix.shape[:2]
                assert abs(h-dpi*4/25.4)<=1.1 and abs(w-dpi*1105/25.4)<=1.1
                v=pix[h//2].astype(float).mean(1)
                counts=[]
                for threshold in [96,128,160]:
                    seg=np.flatnonzero(np.diff(np.r_[False,v<threshold,False])).reshape(-1,2)
                    counts.append(len(seg))
                out.append(dict(motor=engine,ppi=dpi,contagens_96_128_160=counts,
                                cobertura_limiar_128=round(float((v<128).mean()),5)))
                print(engine,dpi,counts,flush=True)
                del pix
    output.mkdir(parents=True,exist_ok=True)
    (output/'trama.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--raiz',type=Path,default=ROOT)
    cli.add_argument('--saida',type=Path,default=ROOT/'testes')
    args=cli.parse_args()
    run(args.raiz.resolve(),args.saida)

