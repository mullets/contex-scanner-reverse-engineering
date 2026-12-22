"""Conferência dos 79 casos regulares, 20 mecânicos e 24 testes combinados da R24."""
from pathlib import Path
import csv
from collections import Counter

def ler(nome):
    with Path(__file__).with_name(nome+'.csv').open(newline='') as arq:
        return list(csv.DictReader(arq))

def casos(nome,folha):
    return {(x['dpi'],x['caso']):x for x in ler(nome) if x['folha']==folha}
base=casos('extracao','R22')
prev=casos('extracao_r23','R23')
nova=casos('extracao_r24','R24')
assert len(base)==len(prev)==len(nova)==79 and base.keys()==nova.keys()==prev.keys()
for anterior,ganho in [(base,'faixa_60_190'),(prev,'faixa_40_230')]:
    mudancas=Counter()
    for chave,r in nova.items():
        ant=anterior[chave]
        assert (ant['x_pol'],ant['y_pol'])==(r['x_pol'],r['y_pol'])
        if ant['saida']!=r['saida']:
            mudancas[r['caso'],r['saida']]+=1
        if r['saida']=='0x440d54':
            assert r['medicoes']=='312' and float(r['erro_media_independente'])<1e-6
        else:
            assert r['saida']=='0x440dd6' and r['medicoes']=='0'
        if r['caso']=='normal':
            assert r['ate_1_nivel']=='312' and float(r['erro_max_canal'])<1
    assert mudancas=={(ganho,'0x440d54'):3}
assert sum(r['medicoes']=='312' for r in nova.values())==67
m=ler('medidas_r24')
assert len(m)==312 and len({r['amostra'] for r in m})==288
assert all(float(r['erro_max_canal'])<1 and float(r['erro_media_independente'])<1e-6 for r in m)
mec=ler('mecanica_r24')
assert len(mec)==len({(r['dpi'],r['series'],r['minimo']) for r in mec})==20
cruz=ler('cruzados_r24')
assert len(cruz)==len({(r['dx_mm'],r['dy_mm'],r['giro_graus'],r['minimo']) for r in cruz})==24
for r in mec+cruz:
    assert r['medias']=='312' and r['saida']=='0x440d54'
    assert float(r['erro_max_rgb_escalado'])<1.22
print('R24 conferida. 79 casos pareados, 312 médias a 200 dpi, 20 ensaios mecânicos e 24 combinados.')
