from pathlib import Path
import json,csv
p=Path(__file__).parent
from arquivo import load
db=load()
assert len(db)==32
with (p/'resultados.csv').open('w') as f,(p/'comandos.csv').open('w') as z:
 w=csv.writer(f);t=csv.writer(z)
 w.writerow('caso etapas decisao comandos imagens distintas analises origemA ativoA origemB ativoB'.split())
 t.writerow('caso ordem cdb pedido tamanho residual retorno dados_ou_sha256 cdb_xp tamanho_xp orb'.split())
 for n,r in db.items():
  assert r['pc']=='0x800000' and r['sha']=='ca92381c504c11322860f151a1ddfbeb1d4cf4003499e0a970d10087879bdc9a'
  fail=any(k[0]=='0x1000cda9' for k in r['logs'])
  assert not any(k[0]=='0x1000cd7a' for k in r['logs'])
  assert fail==(r['steps'][-1]==17)
  assert all(g[2] in (0,4294967295) for g in r['origin'])
  if fail:
   assert len(r['transport'])==58 and len(r['images'])==35
   assert r['checks'][0][:3]==[0,676,10680+(int(n.split("_")[1]) if n.startswith("split_") else 0)]
   assert all(k[2:6]==[-1,-1,-.01,-.01] for k in r['logs'] if k[0]=='metrics')
   assert not any(k[1]=='0x1001b216' for k in r['gates'])
  for i,v in enumerate(r['transport']):
   t.writerow([n,i+1,*v,*r["wire"][i][1:]])
   assert v[4]==0
   if v[0]=='2a008300000400000100':assert v[-1]=='00'
  im=[v for v in r['transport'] if v[0].startswith('280000')]
  assert len(im)==len(r['images'])
  for a,b in zip(im,r['images']):
   assert a[5]==b[2] and a[2]-a[3]==b[3] and a[1]==b[4]
  w.writerow([n,' '.join(map(str,r['steps'])),'reprovou' if fail else 'sem decisao',len(r['transport']),len(im),len(set(v[2] for v in r['images'])),len(r['passes']),*r['gates'][0][4:8]])
for sigma in ['0.05','0.06']:
 runs=[db[f'R03_{sigma}_3_{fill}'] for fill in [0,165,255]]
 assert all(r['gates']==runs[0]['gates'] and r['logs']==runs[0]['logs'] for r in runs)
assert db['R03_0.05_3_0']['passes'][1:3]==[[2,'0x1000463f',1,{'0':3284,'25':18076}],[2,'0x100061b0',1,{'0':21360}]]
print(len(db),sum(len(r['transport']) for r in db.values()),sum(len(r['images']) for r in db.values()))
with (p/'origens.csv').open('w') as f:
 w=csv.writer(f)
 w.writerow('caso leitura pc edi esi eax ecx ebp flags blocoA fimA ativoA blocoB fimB ativoB'.split())
 for n,r in db.items():
  assert len(r['transport'])==len(r['wire'])
  assert all(b==[676,9714,966,10004,0,9038,9038,18076] for b in r['bounds'])
  for old,new,size,orb in r['wire']:
   assert orb==new.ljust(24,'0')
   if old!=new:assert (old,new,size)==('2a008000000100000000','2a008000000100000100',1)
  if r['steps'][-1]!=17:continue
  t=r['init'];pc=lambda s:next(i for i,v in enumerate(t) if v[1]==s)
  assert t[pc('0x10019dc5')][2]==0 and t[pc('0x1001a057')][3]==0
  k=pc('0x1001a5b3')
  assert t[k][4]==676 and t[k+1][4]==0 and t[k+2][7]&64 and t[k+3][1]=='0x1001a89e'
  for v in t[:k+4]:w.writerow([n,*v])
print('Conferência concluída')
assert all(r['entry']==['MakeInstanceOfDerrivedClass','0x10003450','0x1002f64c','0x100037e0','0x40ed27',1,0] for r in db.values())
assert sum(bool(x['checks']) for x in db.values())==30
assert sum(len(x['checks']) for x in db.values())==436
assert all((c[0],c[4],c[6])==(0,0,64) for r in db.values() for c in r['checks'])
import hashlib
for name,h in [('resultados.csv','dbe271a77b4400876f6fe06049ea80adecf25fcd44b9883abf642fd0b85fdd38'),('comandos.csv','5b346037e790a77be8ba111ecc6a631af2671e7f40430db81b830d53907c7a5b')]:
 assert hashlib.sha256((p/name).read_bytes()).hexdigest()==h
print('Entrada, 436 verificações e equivalência com hp27 confirmadas')
