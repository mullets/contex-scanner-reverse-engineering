"""Verifica as tabelas, a decisão do foco e a influência da margem sem emulador."""
from pathlib import Path
from collections import defaultdict
from hashlib import sha256
import csv,math
if not __debug__:raise SystemExit('Use Python sem -O.')
here=Path(__file__).resolve().parent
def rows(name,sha):
    blob=(here/name).read_bytes().replace(b'\r\n',b'\n')
    assert sha256(blob).hexdigest()==sha,name
    return list(csv.DictReader(blob.decode().splitlines()))
p=rows('passos.csv','e69dc8db282532b1380e92cf8174373974c9819702ee705b552d31182f5a47bf')
m=rows('media.csv','501257166515230c896477f07aa589042c922b63cbcb8d0505cb13427d8ab25b')
b=rows('borda.csv','db945da8b3c602af8019feaeb85537e91b4dbadf5611e04a69c74055ae2e5d24')
assert (len(p),len(m),len(b))==(25,46,18)
reg={r['caso']:r for r in p}
assert len(reg)==25
for r in p:
    q=int(r['quadros44'])
    assert math.isclose(float(r['final']),max(.05,float(r['inicio'])-q*float(r['passo'])),abs_tol=1e-12)
    s=list(map(float,r['medias44_45'].split()))
    assert len(s)==(q+1 if q else 0)
    if s:assert all(x<=.7 for x in s[:q-1]) and all(min(x,.85)>.7 for x in s[q-1:])
    if r['caso']=='inicio0.12':assert r['etapa']=='13' and not r['A'] and not r['B']
    else:assert [r[k] for k in ('etapa','A','B')]==['54','0x18a6','0x18a7']
for ids in [['pp','pn','t0','t-0.6','dy0','dy-0.5','dx0','centrada'],['np','nn','dx-0.3']]:
    assert len({reg[n]['medias44_45'] for n in ids})==1
prior=here.parent/'replica'/'direto100.csv'
if prior.exists():
    with prior.open() as f:
        first={r['caso']:r for r in csv.DictReader(f) if r['modo']=='ajuste' and r['selecao']=='A'}
    assert len(first)==4
    for name,r in first.items():assert reg[name]['sha256_sinais']==r['sha256_sinais']
it=defaultdict(list)
for r in m:it[r['caso']].append(r)
assert len(it)==4
np={}
for name,table in it.items():
    buf=[]
    for k,r in enumerate(table):
        num,den=map(int,(r['minimo'],r['maximo']))
        ins=min(.1,num/den) if den<30 else num/den
        assert ins==float(r['amostra'])
        buf=buf[1:]+[ins] if buf else [ins]*10
        assert math.isclose(float(r['media']),math.fsum(buf)/10,abs_tol=1e-12)
        if not k%2:continue
        assert r['amostra']==table[k-1]['amostra']
        if k>1:
            j=(k-3)//2
            assert math.isclose(float(reg[name]['medias44_45'].split()[j]),float(r['media']),abs_tol=1e-12)
        if name=='np':np[max(50,100-10*(k//2))]=den,int(r['fim_maximo'])
for r in b:
    assert int(r['alto8'])-int(r['baixo8'])==int(r['contraste'])
    assert (int(r['picos_brancos'])>=8)==(int(r['alto8'])==195)
    if float(r['dx_A'])<0:assert np[round(1000*float(r['sigma']))]==(int(r['contraste']),int(r['fim']))
print('Conferidos 25 casos de A, 46 atualizações de média e 18 projeções da borda.')
