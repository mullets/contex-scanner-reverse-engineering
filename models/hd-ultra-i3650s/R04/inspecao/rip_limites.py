"""Ensaio complementar de limite de rasterização e antisserrilhamento."""
from rip import (ArgumentParser, ROOT, Path, TemporaryDirectory, RES, LIMITE, N,
                 faixa, medir, pdfium, subprocess, Image, np, json, csv)

def ensaio(base,plotter,saida):
    rows=[]
    with TemporaryDirectory() as temp:
        for giro,src in [(0,base),(90,plotter)]:
            for setor,i,f,n in [('inteiro',0,1105,N),('A',0,LIMITE,1812),('B',LIMITE,1105,N-1812)]:
                pdf=Path(temp)/f'g{giro}_{setor}.pdf'
                faixa(src,pdf,giro,i,f)
                if setor=='inteiro':
                    with pdfium.PdfDocument(pdf) as doc:
                        for ppi in (730,735,736,737,738,740,752,768):
                            bmp=doc[0].render(scale=ppi/72,grayscale=True)
                            row=medir(bmp.to_numpy().squeeze(),ppi,giro,i,f,n)
                            rows.append(dict(giro=giro,setor=setor,ppi=ppi,motor='PDFium',**row))
                            bmp.close()
                pgm=pdf.with_suffix('.pgm')
                for ppi in RES:
                    cmd=['gs','-q','-dSAFER','-dBATCH','-dNOPAUSE','-dPDFSTOPONERROR','-sDEVICE=pgmraw',
                         '-dGraphicsAlphaBits=4',f'-sOutputFile={pgm}',f'-r{ppi}',str(pdf)]
                    subprocess.run(cmd,check=True,capture_output=True)
                    with Image.open(pgm) as img:
                        row=medir(np.asarray(img),ppi,giro,i,f,n)
                    rows.append(dict(giro=giro,setor=setor,ppi=ppi,motor='Ghostscript_AA4',**row))
                    pgm.unlink()
    saida.mkdir(exist_ok=True,parents=True)
    with (saida/'rip_limites.csv').open('w',encoding='utf8',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    for motor in ('PDFium','Ghostscript_AA4'):
        tt=[r for r in rows if r['motor']==motor]
        print(motor,'completos a 128',sum(r['integra_128'] for r in tt),'de',len(tt))

if __name__=='__main__':
    c=ArgumentParser(description=__doc__)
    c.add_argument('--pdf',type=Path)
    c.add_argument('--plotter',type=Path)
    c.add_argument('--saida',type=Path,default=Path.cwd())
    opt=c.parse_args()
    ensaio(opt.pdf or next(ROOT.glob('*Full_Calibration*.pdf')),
           opt.plotter or next((ROOT/'inspecao').glob('*Plotter*.pdf')),opt.saida)
