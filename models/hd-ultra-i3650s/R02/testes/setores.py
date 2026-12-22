"""Reensaio digital em duas janelas independentes para isolar efeitos de largura do raster."""
from pathlib import Path
import argparse
from tempfile import TemporaryDirectory
import json
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
import numpy as np
from motores import ROOT, render, linha


def run(root,out):
    file,=root.glob('*Full_Calibration*.pdf')
    counts={}
    with TemporaryDirectory() as tmp:
        folder=Path(tmp)
        for i,(x,w) in enumerate([(0,552.5),(552.5,552.5)]):
            pdf=folder/f'janela{i}.pdf'
            wr=PdfWriter()
            p=wr.add_page(PdfReader(file).pages[0])
            p.mediabox=RectangleObject([x*72/25.4,(593-430)*72/25.4,(x+w)*72/25.4,(593-426)*72/25.4])
            p.cropbox=p.mediabox
            wr.write(pdf)
            t=file.with_suffix('.svg').read_text(encoding='utf-8')
            t=t.replace('width="1105mm" height="593mm" viewBox="0 0 1105 593"',
                        f'width="{w}mm" height="4mm" viewBox="{x} 426 {w} 4"')
            pdf.with_suffix('.svg').write_text(t,encoding='utf-8')
            for engine,pix in render(pdf,1200,folder):
                assert abs(pix.shape[1]-1200*w/25.4)<1.1
                counts.setdefault(engine,[]).append(len(linha(pix[pix.shape[0]//2].mean(axis=1)<128)))
                del pix
    for engine,values in counts.items():
        print(engine,values,sum(values))
    out.mkdir(parents=True,exist_ok=True)
    (out/'setores_1200.json').write_text(json.dumps(counts,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--saida',type=Path,default=ROOT/'testes')
    run(ROOT,cli.parse_args().saida)
