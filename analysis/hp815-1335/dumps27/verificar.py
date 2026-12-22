import json,csv,math
from pathlib import Path
d=Path(__file__).parent
db=json.loads((d/'trace.json').read_text())
assert len(db)==69
series={}
with (d/'resultados.csv').open('w') as f:
 w=csv.writer(f)
 w.writerow('caso etapas decisao17 estadoA estadoB origemA ativoA origemB ativoB fimB transicaoE transicaoD SWU_BE SWU_BD'.split())
 for n,r in db.items():
  assert r['sha']=='ca92381c504c11322860f151a1ddfbeb1d4cf4003499e0a970d10087879bdc9a' and r['pc']=='0x800000'
  fail=any(k[0]=='0x1000cda9' for k in r['logs'])
  assert fail==(17 in r['steps']) and not any(k[0]=='0x1000cd7a' for k in r['logs'])
  g=next((k for k in r['gates'] if k[1]=='0x10019d0e'),None)
  w.writerow([n,' '.join(map(str,r['steps'])),'reprovou' if fail else 'sem decisao']+([] if not g else [*g[2:8],g[15],*g[13:15],*g[10:12]]))
  if fail:
   assert r['checks'][0][:5]==[0,676,10680,g[7],0] and g[2:4]==[6,7] and g[8:12]==[-1]*4
   assert not any(k[1]=='0x1001b216' for k in r['gates'])
  if n.endswith('semA') and (n.startswith('R03_3') or n.startswith('varredura')):
   assert g[2:4]==[5,1]
   for delta,y in zip((g[13]-g[7],g[15]-g[14]),g[10:12]):
    assert abs(delta*25.4/(g[16]*.7)-y)<1e-9
   if '0.06' not in n:series[g[15]-10680]=g[11]
assert sorted(series)==list(range(10003,10034))
print(len(db),min(series.values()),max(series.values()))
for k,y in series.items():assert abs(y-series[10003]-(k-10003)*25.4/(421*.7))<1e-9
for end in (10003,10033):
 r=db[f'R03_3_0.05_{end}_semA']
 g=next(k for k in r['gates'] if k[1]=='0x10019d0e')
 print(end,'soma',sum(g[10:12]),'dif',abs(g[10]-g[11]))
