"""Reexecuta o detector nativo de marcador em todos os estados de entrada."""
from conferir_sm import *
def identificar(args):
    grupo,g,_,prev,via,_=args
    pt=carregar(via)[grupo]
    assert pt['anterior']==prev and pt['geometria']==g
    x=sm.projetar_luz(pdf,200,g,1,prev,'srgb')(1)
    s=sm.Memoria();s.abrir()
    pages,n=sm.pagina(38,0)
    c1=s.r(s.dev+0x1c8);s.write(c1,pages[0xc1])
    r=sm.identificar(s,x,200)
    s.check()
    assert r==pt['identificacao'] and r['ok']
    return [grupo,via,pt['tag'],sm.sha(x.tobytes()),r['classe'],r['versao'],r['IT8'],r['limiar'],int(r['ok'])]
if __name__=='__main__':
    tarefas=[args for via in ('hp','todos') for args in sm.jobs(via)]
    assert len(tarefas)==16
    with ProcessPoolExecutor(2) as pool:resultado=list(pool.map(identificar,tarefas))
    with (local/'marcadores.csv').open('w',newline='') as arq:
        w=csv.writer(arq,lineterminator='\n')
        w.writerow('grupo via quadro_pt quadro_en classe versao IT8 limiar ok'.split())
        w.writerows(resultado)
    print('Identificações idênticas',len(resultado))
