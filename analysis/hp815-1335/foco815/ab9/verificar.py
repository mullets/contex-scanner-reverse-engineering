"""Confere as três tabelas usando apenas a biblioteca padrão."""
from pathlib import Path
import csv,itertools
from fractions import Fraction as F
if not __debug__:raise RuntimeError('Executar com asserções ativas')
base=Path(__file__).resolve().parent
def ler(nome):
    with (base/nome).open(encoding='utf8') as f:return list(csv.DictReader(f))
def media(seq):
    v=0.0
    for x in seq:v+=x
    return v*.1
def status(v):
    # A subtração entre os dois doubles é exata em 64 bits de significando no x87.
    return 'OK' if F(v)>=F(.8)-F(.005) else 'Failed'
assert F(.8)-F(.005)-F(.795)==F(5,2**60)
j=ler('janelas.csv')
assert len(j)==16
assert [(r['caso'],float(r['inclinacao_A']),float(r['sigma_A'])) for r in j]==list(itertools.product(('pp','pn'),(.36,0),(.05,.059,.06,.061)))
for r in j:
    for cam in 'AB':
        assert int(r[cam+'_pico8'])-int(r[cam+'_vale8'])==int(r[cam+'_contraste'])
        assert r['status_'+cam]=='OK' and float(r['foco_'+cam])>.70
    s=float(r['sigma_A'])
    assert int(r['A_contraste'])=={.05:106,.059:86,.06:84,.061:81}[s]
    assert int(r['B_contraste'])==105 and int(r['B_de'])==11643 and int(r['B_ate_excl'])==(11779 if r['caso']=='pp' else 11781)
    if s==.06:assert (int(r['A_de']),int(r['A_ate_excl']))==(9168,9314)
    a,b=int(r['A_contraste']),int(r['B_contraste'])
    v=min(a,b)/max(a,b)
    assert v==float(r['AB_bruto']) and media([v]*10)==float(r['AB_acumulado'])
    assert status(float(r['AB_acumulado']))==r['status']
    assert len(bytes.fromhex(r['sha256']))==32
for p in [0,8]:
    for k in range(4):
        assert all(j[p+k][nome]==j[p+k+4][nome] for nome in j[p+k] if nome!='inclinacao_A')
lim=ler('limites.csv')
assert [(int(r['A']),int(r['B'])) for r in lim]==[(158,200),(159,200),(101,127),(160,200),(200,159),(127,101),(105,105),(29,29),(30,30)]
for r in lim:
    a,b=int(r['A']),int(r['B'])
    v=media([min(a,b)/max(a,b)]*10)
    assert v==float(r['AB']) and r['status']==status(v)
    for cam in 'AB':
        assert r['status_'+cam]==('Failed' if int(r[cam])<30 else 'OK')
hist=ler('historico.csv')
assert len(hist)==22
jan=[]
for i,r in enumerate(hist,1):
    assert int(r['leitura'])==i
    if i==3:
        assert not r['AB_bruto'] and r['status']=='sem_medida'
    else:
        esperado=.8 if i==1 else (81/105 if i<=12 else 105/106)
        assert float(r['AB_bruto'])==esperado
        jan=jan[1:]+[esperado] if jan else [esperado]*10
        assert r['status']==status(media(jan))
    assert media(jan)==float(r['AB_acumulado'])
print('Conferidos 16 estados ópticos, 9 controles sintéticos e 22 leituras na mesma instância.')
