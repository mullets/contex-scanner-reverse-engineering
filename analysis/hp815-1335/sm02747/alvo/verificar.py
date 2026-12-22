"""Confere os relatórios sem depender dos originais privados."""
import csv
from collections import Counter
from pathlib import Path

def linhas(nome, n):
    with Path(__file__).with_name(nome+'.csv').open(newline='') as arq:
        linhas = list(csv.DictReader(arq))
    assert len(linhas) == n
    return linhas

js = linhas('janelas', 16)
assert len({(r['largura_pol'],r['classe'],r['sem_incremento']) for r in js}) == 16
for r in js:
    assert (r['w1200'],r['h1200']) == ('9600','8400')
    assert int(r['y1200']) == 1201-int(r['sem_incremento'])
    if r['classe']=='2':
        assert r['x1200']=={'36':'720','40':'3120','42':'3960','42.4':'3960'}[r['largura_pol']]

e = linhas('extracao',100)
assert len({(r['folha'],r['caso'],r['dpi']) for r in e})==100
assert Counter(r['folha'] for r in e)=={'R20':14,'R21':7,'R22':79}
rejeitar = {'deslocamento_-12_0.0000','deslocamento_12_0.0000',
            'classe_1','branco','faixa_60_190'}
for r in e:
    if r['folha']!='R22' or r['caso'] in rejeitar:
        assert r['saida']=='0x440dd6' and r['medicoes']=='0'
        if r['folha']!='R22':
            assert r['ultimo_evento'].endswith('FindDarkUp')
    else:
        assert r['saida']=='0x440d54' and r['medicoes']=='312'
        assert float(r['erro_media_independente'])<1.e-6
        if r['caso']=='sem_cores_internas':
            assert float(r['erro_max_canal'])>=150
        if r['caso']=='normal' or r['caso'].startswith('deslocamento'):
            assert float(r['erro_max_canal'])<1 and r['ate_1_nivel']=='312'
for f in ('R20','R21','R22'):
    assert {int(r['dpi']) for r in e if r['folha']==f and r['caso']=='normal'}=={100,150,200,300,400,421,600}

m=linhas('medidas',312)
assert len({r['amostra'] for r in m})==288
for r in m:
    assert float(r['erro_max_canal'])<1 and float(r['erro_media_independente'])<1.e-6
    assert 0<=int(r['x1'])<=int(r['x2'])<1600
    assert 0<=int(r['y1'])<=int(r['y2'])<1400
me=linhas('mecanica_alvo',16)
assert len({(r['folha'],r['dpi'],r['series'],r['minimo']) for r in me})==16
for r in me:
    if r['folha']=='R22':
        assert r['saida']=='0x440d54' and r['medias']=='312'
        assert float(r['erro_max_rgb_escalado'])<1.06
    else:
        assert r['folha']=='R20' and r['saida']=='0x440dd6' and r['medias']=='0'
print('Conferidos 16 retângulos, 100 casos de extração, 312 médias e 16 casos de regulagem simulada.')
