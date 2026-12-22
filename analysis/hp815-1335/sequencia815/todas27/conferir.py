"""Confere os percursos registrados sem requerer os originais."""
import csv
from pathlib import Path
with Path(__file__).with_name('teste27.csv').open() as f:
    linhas=list(csv.DictReader(f))
assert len(linhas)==32
for i,r in enumerate(linhas):
    n=i//2+1
    assert r['id']==f'T27-{n:02d}'+('AB'[i%2])
    assert r['ultima']==r['etapas'].split()[-1]
    if n<=12:assert r['mesmo_sinal_re27']=='1'
    if n<=5 or n==14:
        assert r['ultima']=='54' and r['codigo46']=='3'
        assert r['recurso_A']==r['recurso_B']=='0x18a6'
    if n<=4:
        assert r['comandos_zoom']=='0'
        assert r['focoA']==r['focoB']==r['focoAB']=='OK'
        assert r['divergencias10']=='0'
    if n==5 and r['selecao']=='B':
        assert r['comandos_zoom']=='6' and abs(float(r['erro_final48']))<.1
    if n==6:assert r['ultima']==('54' if r['selecao']=='A' else '48')
    if n in (7,13):assert r['ultima']=='46' and r['codigo46']=='4'
    if 8<=n<=12:assert r['ultima']=='13' and r['leituras_foco']=='0'
    if n>=15:assert r['ultima']=='15' and int(r['leituras_foco'])>24
print('Percursos conferidos',len(linhas))
