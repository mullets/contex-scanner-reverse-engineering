"""Verificação dos registros da R23 sem o SM.exe."""
from pathlib import Path
import csv
from collections import Counter
def ler(nome):
    with Path(__file__).with_name(nome+'.csv').open(newline='') as arq:
        return list(csv.DictReader(arq))
base={(x['dpi'],x['caso']):x for x in ler('extracao') if x['folha']=='R22'}
nova={(x['dpi'],x['caso']):x for x in ler('extracao_r23')}
assert len(base)==len(nova)==79 and base.keys()==nova.keys()
mudancas=Counter()
for chave,r in nova.items():
    ant=base[chave]
    assert r['folha']=='R23'
    assert (ant['x_pol'],ant['y_pol'])==(r['x_pol'],r['y_pol'])
    if ant['saida']!=r['saida']:
        mudancas[r['caso'],r['saida']]+=1
    if r['saida']=='0x440d54':
        assert r['medicoes']=='312' and float(r['erro_media_independente'])<1e-6
    else:
        assert r['saida']=='0x440dd6' and r['medicoes']=='0'
    if r['caso']=='normal':
        assert r['ate_1_nivel']=='312' and float(r['erro_max_canal'])<1
assert mudancas=={('faixa_40_230','0x440dd6'):3,('faixa_60_190','0x440d54'):3}
m=ler('medidas_r23')
assert len(m)==312 and len({r['amostra'] for r in m})==288
assert all(float(r['erro_max_canal'])<1 and float(r['erro_media_independente'])<1e-6 for r in m)
mec=ler('mecanica_r23')
assert len(mec)==len({(r['folha'],r['dpi'],r['series'],r['minimo']) for r in mec})==32
for r in mec:
    falha=(r['folha'],r['minimo']) in {('R22','60'),('R23','40')}
    assert r['medias']==('0' if falha else '312')
    if not falha: assert float(r['erro_max_rgb_escalado'])<1.22
print('R23 conferida. 79 casos pareados, 312 médias a 200 dpi e 32 ensaios mecânicos das duas revisões.')
