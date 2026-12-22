"""Checagem dos agregados publicados sem o IT8 da HP."""
from pathlib import Path
import csv
import json
from math import isclose

if not __debug__:
    raise RuntimeError('Executar sem -O')
base=Path(__file__).resolve().parent
meta=json.loads((base/'controle.json').read_text())
with (base/'controle.csv').open() as f:
    rows=list(csv.DictReader(f))
assert meta['sha256_pdf']=='35b27be2ea3787b577a17cee67ea45b697afbe5aa1463509888b54c740c439b0'
assert meta['sha256_it8']=='d0ba3a13845e3bc9d638622a388d4320ebedabb4c7e2f4ad305a531f401b2c5e'
assert meta['n']==288 and meta['fora']==34
assert meta['abaixo_por_canal']==[26,0,8] and meta['acima_por_canal']==[0,0,0]
assert meta['RGB_unicos_vetor']==288 and meta['RGB_unicos_8bits']==286
assert meta['diferenca_max_digital_8bits']<1 and meta['diferenca_max_200_600']==0
assert len(meta['pares_repetidos_DE00'])==2 and all(0<a<.23 for a in meta['pares_repetidos_DE00'])
groups={'todas':288,'dentro':254,'fora':34,'cinzas':24}
methods={'XYZ_referencia':['XYZ_Lab','Lab_PCS_16'],'PDF_vetor':['sRGB'],'raster600':['sRGB'],
         'raster200':['sRGB','ICC_todas_CV','ICC_sem_recorte_CV','ICC_todas_treino','ICC_sem_recorte_treino']}
for name in ('desfoque_05mm','dx_2mm','inclinacao_04','contraste52','dominante','gama_110'):
    methods[name]=['sRGB','ICC_todas_CV','ICC_sem_recorte_CV','ICC_nominal_CV']
d={(r['cenario'],r['metodo'],r['grupo']):r for r in rows}
assert len(d)==len(rows)==132
assert set(d)=={(s,m,g) for s,ms in methods.items() for m in ms for g in groups}
for (s,m,g),r in d.items():
    n=int(r['n'])
    assert groups[g]==n
    assert 0<=int(r['acima_5'])<=int(r['acima_2'])<=int(r['acima_1'])<=n
    assert 0<=float(r['mediana_DE00'])<=float(r['p95_DE00'])<=float(r['max_DE00'])
    assert 0<=float(r['media_DE00'])<=float(r['max_DE00'])
    if g=='todas':
        for k in ('acima_1','acima_2','acima_5'):
            assert int(r[k])==sum(int(d[s,m,h][k]) for h in ('dentro','fora'))
        assert isclose(float(r['media_DE00']),sum(groups[h]*float(d[s,m,h]['media_DE00']) for h in ('dentro','fora'))/n,abs_tol=.000011)
        assert float(r['max_DE00'])==max(float(d[s,m,h]['max_DE00']) for h in ('dentro','fora'))
for g in groups:
    assert d['raster200','sRGB',g] | {'cenario':'raster600'}==d['raster600','sRGB',g]
z=d['raster200','sRGB','todas']
assert (z['acima_2'],z['acima_5'])==('23','7')
assert float(z['max_DE00'])>10 and float(d['raster200','sRGB','dentro']['max_DE00'])<1
assert float(d['raster200','ICC_todas_CV','todas']['media_DE00'])>float(z['media_DE00'])
assert float(d['dominante','ICC_nominal_CV','todas']['media_DE00'])>4
assert float(d['dominante','ICC_todas_CV','todas']['media_DE00'])<1
assert float(d['XYZ_referencia','Lab_PCS_16','todas']['max_DE00'])<.32
print('R20 | 132 grupos, 288 amostras, 34 fora da gama sRGB. Coerência dos agregados confirmada.')
