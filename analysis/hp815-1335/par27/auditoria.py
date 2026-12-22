from pathlib import Path
import base64,csv,gzip,json
from collections import Counter
p=Path(__file__).parent
d={}
for name in ('02746','02885','ciclo','negativos','kit','lente'):
 data=json.loads(gzip.decompress(base64.b64decode((p/(name+'.json.gz.b64')).read_bytes())))
 assert not set(d).intersection(data)
 d.update(data)
assert len(d)==64
hs={n:h for h,n in (line.split() for line in (p/'hashes.txt').read_text().splitlines())}
with (p/'resultados.csv').open('w') as f,(p/'etapa46.csv').open('w') as g,(p/'etapa54.csv').open('w') as h:
 w,m,v=map(csv.writer,(f,g,h))
 w.writerow('caso etapas foco44 limite44 resposta46 erro48_inicial erro48_final ajustes_B statusA statusB'.split())
 m.writerow('caso quadro analise cam flagA flagB resposta sha256A sha256B'.split())
 v.writerow('caso camera recurso ok swu1 swu2 vpu1 vpu2 foco medicao38 medicao40'.split())
 for k,r in d.items():
  j=r['cam'];new=k[:5]=='02885';prefix='cd2/' if new else ''
  assert (r['sha'],r['exe'])==(hs[prefix+'CamAdjWz.dll'],hs[prefix+'SCANtst6.exe'])
  assert r['origin'] and all((a,x) in [('0x100199c8',4294967295),('0x10019e9f',0),('0x1001a105',0)] for _,a,x in r['origin'])
  assert r['checks'] and all(t[0]==0 for t in r['checks'])
  if new:
   assert all(t[4]==t[5]+400 and not t[6] for t in r['checks'])
  focus=[t[3+2*j:5+2*j] for t in r['logs'] if t[:2]==['focus','0x1000f50c']]
  flags=[t for t in r['branch'] if t[4]=='0x10004944']
  reads=[t for t in r['branch'] if t[4]=='0x1000f744']
  assert len(flags)==len(reads) or (len(flags)==len(reads)+1 and r["pc"]=="0x10012060" and r["events"][-1][1+j]==4)
  for x,y in zip(flags,reads):
   code=y[12+j]
   assert x[:2]==y[:2] and x[5]==y[5]==j and code==(3 if x[6+j] else 4)
   m.writerow([k,*x[:2],j,*x[6:8],code,*r['signals'][x[0]-1][3:]])
  resp=reads[0][12+j] if reads else ''
  if r['mode']=='HP':assert r['steps'][-1]==44 and not reads and focus[-1][0]<.05
  if r['mode']=='HPmix' or r['mode'].startswith('kitHP'):
   hp=d[k[:5]+'_HP_'+k[-1]]
   assert all(s[3:]==hp['signals'][0][3:] for s in r['signals'] if s[1]==46)
  if r['mode']=='R03' and r['level'] is None:
   assert resp==(3 if new else 4)
   assert flags[0][6:8]==([1,1] if new else [0,0])
   assert len({tuple(t[3:]) for t in r['signals']})==1
   assert r['signals'][0][3:]==d['02746_R03_A']['signals'][0][3:]
  if r['mode']=='f.044' or r['mode']=='ciclo':
   assert 44 in r['steps'] and 46 in r['steps'] and focus[-1][0]>focus[-1][1]
  targets=[t[2] for t in r['logs'] if t[0]=='target']
  adjustments=[t[2] for t in r['logs'] if t[0]=='ajuste']
  status=[t for t in r['logs'] if t[0]=='verdict']
  if r['steps'][-1]==54:
   expected=('0x18a7',0) if r['mode']=='branco54' else ('0x18a6',1)
   assert [t[2:5] for t in status]==[[i,*expected] for i in (0,1)]
   assert r['pc']=='0x800000' and resp==3 and new and r['level'] is None
   for t in status:v.writerow([k,*t[2:]])
  if r['mode'] in ('auto','ciclo') or r['mode'].startswith('ideal'):
   assert r['steps'][-1]==54
   if j==1 and not r['mode'].startswith('ideal'):
    assert len(adjustments)==6 and abs(targets[-1])<.1 and abs(targets[0])>.1
    assert len({t[3] for t in r['signals'] if t[1]>=48})==1
  w.writerow([k,' '.join(map(str,r['steps'])),*(focus[-1] if focus else ['','']),resp,targets[0] if targets else '',targets[-1] if targets else '',len(adjustments),*([t[3] for t in status] or ['',''])])
print(len(d),'ensaios',Counter((k[:5],r['steps'][-1]) for k,r in d.items()))
for cam in 'AB':
 key='02885_kitR03_lente_.050_'+cam
 r=d[key]
 assert r['steps']==[1,2,3,4,5,6,11,12,14,15,17,43,44,45,46]+([47,48] if cam=='B' else [])+[51,52,53,54]
 assert all(t[6:8]==[1,1] for t in r['branch'] if t[4]=='0x10004944')
 assert all(t[3:]==d['02885_R03_A']['signals'][0][3:] for t in r['signals'] if t[1]==46)
 assert [t[2] for t in r['logs'] if t[0]=='ajuste']==(list(range(1,7)) if cam=='B' else [])
 assert d[key.replace('R03','HP')]['steps'][-1]==(52 if cam=='A' else 48)
 print(key, [v[3] for v in r['logs'] if v[0]=='verdict'])
