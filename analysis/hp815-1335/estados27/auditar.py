from arquivo import *
import csv,math
from collections import Counter
folder=Path(__file__).parent
d=load()
d.update(json.loads(gzip.decompress(base64.decodebytes((folder/'extras.json.gz.b64').read_bytes()))))
assert len(d)==34
with (folder/'estados.csv').open('w') as f,(folder/'comparacao.csv').open('w') as g:
 w=csv.writer(f);c=csv.writer(g)
 w.writerow('caso imagem analise pc evento offset valor A_antes B_antes blocoA ativoA blocoB ativoB selecionada picoA picoB'.split())
 c.writerow('caso seletor camera etapas resultado analises A483 B483 A6 B7 primeiraB ultimaB marca1B marca2B mm_B'.split())
 for n,r in d.items():
  assert r['sha']=='ca92381c504c11322860f151a1ddfbeb1d4cf4003499e0a970d10087879bdc9a'
  for v in r['rows']:
   assert v[:3] in ([253,8192,7],[252,16384,9])
   assert v[7:13]==[64,64,10744,10744,10680,10680]
   assert v[13:16]==([32040,32040,64080] if v[2]==7 else [10680,10680,21360])
  h=r['history'];nb=len(r['passes'])
  for e in h:
   if e[1]<=1:w.writerow([n,*e])
  counts=Counter((x[2],x[4]) for x in h if x[3]=='write')
  for k in (16,20):assert counts['0x10019b1e',k]==nb
  cmp=[e for e in h if e[2]=='0x1001a483']
  a=[e for e in cmp if e[4]==16];b=[e for e in cmp if e[4]==20]
  assert len(a)==nb
  assert all(e[6:8]==[5,5] for e in b)
  assert all(e[6:8]==[1,1] for e in a if e[6]!=5)
  assert counts['0x1001a89e',16]==counts['0x1001ddeb',20]==len(r['checks'])==len(r['late'])==nb-len(b)
  assert all((e[0],e[4],e[6])==(0,0,64) for e in r['checks'])
  for v in r['late']:
   assert v[1]==1 and v[4:6]==[-1,-1] and v[6]==v[3]-v[2]
   assert math.isclose(v[8],v[6]*25.4/v[7]) and v[-1]=='0x1001ddeb'
  result='sem decisão da etapa 17'
  if r['steps'][-1]==17:
   assert r['steps']==[11,12,14,15,17]
   assert [x[1] for x in r['logs'] if x[0]=='0x1000cc96']==[0,1]
   assert len([x for x in r['logs'] if x[:2]==['0x10022610','0x10034838']])==2
   assert not any(x[0]=='0x1000cc84' for x in r['logs'])
   assert all(v[2:6]==[-1,-1,-0.01,-0.01] for v in r['logs'] if v[0]=='metrics')
   assert all(v[6]==9037 for v in r['late'])
   result='ajustar A e B'
  c.writerow([n,r['rows'][0][6],'AB'[a[0][12]],' '.join(map(str,r['steps'])),result,nb,len(a),len(b),counts['0x1001a89e',16],counts['0x1001ddeb',20],*(r['late'][0][2:6]+[r['late'][0][8]] if r['late'] else ['']*5)])
print(Counter(r['steps'][-1] for r in d.values()))
for k in ['transport','images','passes','checks','rows']:print(k,sum(len(r[k]) for r in d.values()))
