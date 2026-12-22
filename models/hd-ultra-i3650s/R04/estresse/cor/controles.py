"""Testes adicionais, execute com --r04 e --it8."""
from pathlib import Path
from argparse import ArgumentParser, Namespace
from tempfile import TemporaryDirectory
import numpy as np
from scipy.integrate import quad
import abertura as a

def testar(p,it8):
    cfg=Namespace(pdf=next(p.glob('*Full_Calibration_R04.pdf')),it8=it8,
                  posicoes=p/'dados/posicoes.csv',cor00=p/'validacao/cor00.py')
    with TemporaryDirectory() as td:
        d=Path(td)
        casos=[]
        for f in [next((p/'testes').glob('*A4*.pdf')),next((p/'inspecao').glob('*Plotter*.pdf'))]:
            casos.append({'pdf':f})
        pos=d/'pos.csv'
        pos.write_text(cfg.posicoes.read_text().replace('GS0,48.5','GS0,48.6'))
        casos += [{'posicoes':pos},{'it8':pos}]
        for mudanca in casos:
            try:
                a.ler(Namespace(**(vars(cfg)|mudanca)))
            except ValueError as e:
                print('Rejeitado',e)
            else:
                raise RuntimeError(mudanca)
        cor,lab,wp,pc,bx,ras=a.ler(cfg)
        a.ensaio(cor,pc,bx,d)
        a.efeitos(cor,lab,wp,d)
        for f in d.glob('*.csv'):
            if f==pos:
                continue
            a.exigir(f.read_bytes()==Path(__file__).with_name(f.name).read_bytes(),f.name)
            print(f.name,'coincide')
    rng=np.random.default_rng(218)
    erros=[]
    for _ in range(80):
        x,y=rng.uniform(-2,2,size=2)
        r=rng.uniform(1,4)
        l,t,b,g=[-3.25-x,-3.25-y,3.25-x,3.25-y]
        def comprimento(z):
            k=np.sqrt(max(0,r*r-z*z))
            return max(0,min(g,k)-max(t,-k))
        q=[0]
        for n in (t,g):
            if abs(n)<r:
                v=np.sqrt(r*r-n*n)
                q += [-v,v]
        area=quad(comprimento,max(l,-r),min(b,r),points=q)[0]
        erros.append(abs(a.fora(l,t,b,g,r)-(1-area/(np.pi*r*r))))
    print('Maior erro entre as integrais',max(erros))
    a.exigir(max(erros)<1e-8,'Revise a integração do disco')

if __name__=='__main__':
    par=ArgumentParser(description=__doc__)
    par.add_argument('--r04',type=Path,required=True)
    par.add_argument('--it8',type=Path,required=True)
    args=par.parse_args()
    testar(args.r04,args.it8)
