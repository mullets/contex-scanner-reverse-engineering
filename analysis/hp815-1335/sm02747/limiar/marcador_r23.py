"""Repete as 484 entradas do ensaio R22 com a R23. Use --verificar para apenas comparar os CSV."""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

def iniciar():
    global l,m,dif
    import limiar as l, reamostrar as m
    import numpy as np
    antiga=l.ler(l.R22,'e1deb72563d29aceabcabddbd17ba9a03df8282dfdcb5aa39266ebd567f52420')
    l.R22=Path('../alvo/CAMP_HP815_4200_Contex_R23.pdf')
    nova=l.ler(l.R22,'a548a0ea17c3bf39b8475c43bd713e56cb5805920b0f4c545f21d4c55dbf3234')
    l.imagens={'R23':nova}
    dif=[int(np.sum(antiga!=nova)), int(np.sum(antiga[500:760,560:1070]!=nova[500:760,560:1070]))]
    assert dif[1]==0

def rodar(p):
    if isinstance(p,int):
        return [r+dif for r in m.rodar(('R23',p))]
    return [l.executar(p)+['','','','','']+dif]

def registros(nome):
    with open(nome,newline='') as arq:
        return list(csv.DictReader(arq))

def verificar():
    a=[r for nome in ('limiar.csv','reamostrar.csv') for r in registros(nome) if r['pdf']=='R22']
    b=registros('marcador_r23.csv')
    assert len(a)==len(b)==484
    for x,y in zip(a,b):
        assert y['pdf']=='R23' and y['dif_marcador_px']=='0'
        assert all(x[k]==y[k] for k in x.keys()-{'pdf','T'}), (x,y)
    print('484 decisões iguais às da R22. Diferenças no limiar T',sum(x['T']!=y['T'] for x,y in zip(a,b)))
    print('Pixels diferentes na janela e no marcador',b[0]['dif_janela_px'],b[0]['dif_marcador_px'])

if __name__=='__main__':
    if '--verificar' not in sys.argv:
        import limiar as mod
        casos=[('R23',c,b,w) for p,c,b,w in mod.casos() if p=='R22']+[1,3,6]
        with ProcessPoolExecutor(max_workers=4,initializer=iniciar) as pool,open('marcador_r23.csv','w') as f:
            out=csv.writer(f,lineterminator='\n')
            out.writerow(list(registros('reamostrar.csv')[0])+['dif_janela_px','dif_marcador_px'])
            for linhas in pool.map(rodar,casos):
                out.writerows(linhas)
                f.flush()
    verificar()
