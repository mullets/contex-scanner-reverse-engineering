"""Audita registros com Python padrão. --empacotar reconstitui a evidência e os CSVs."""
import gzip,base64,csv,sys,json,io
from collections import Counter
from pathlib import Path
p=Path(__file__).resolve().parent
pack='--empacotar' in sys.argv
ev=p/'evidencia.json.gz.b64'
if pack:
 data={f.stem:json.loads(f.read_text()) for f in sorted(p.glob('*.json'))}
else:data=json.loads(gzip.decompress(base64.b64decode(ev.read_bytes())))
assert len(data)==84
summary=[['caso','camera','ultima','codigo46','comandos_ampliacao','erro_inicial48','erro_final48','estadoA','estadoB','x_mm','y_mm','inclinacao_mm_em_205mm','ampliacao','sigma_mm','etapas']]
motion=[['caso','camera','ordem','x_mm','y_mm','inclinacao_mm_em_205mm','ampliacao','sigma_mm']]
def fmt(v):return round(v,7)
answers={'0x18a6':'OK','0x18a7':'Ajustar'}
tot=Counter()
for key,r in data.items():
 cam=r['cam'];letter='AB'[cam];n=r['name']
 assert key==n+'_'+letter
 assert r['sha']=='2f9e734e07d9e7e021f2031c507e854494421bc58134e13741ccfb93044cd057'
 assert r['exe']=='dac5f2ff1a55f6d0599c6aecf187ac870e80b9e4c617717ef6dabd582c6e16b7'
 assert r['origin'] and len(r['origin'])%3==0
 for i,(k,a,v) in enumerate(r['origin']):
  assert (a,v)==[('0x100199c8',4294967295),('0x10019e9f',0),('0x1001a105',0)][i%3]
 assert r['checks'] and all(z[0]==0 and z[4]==z[5]+400 for z in r['checks'])
 g=[z for z in r['branch'] if z[4]=='0x1000f744']
 codes={z[12+cam] for z in g}
 last=r['steps'][-1]
 if 46 in r['steps']:
  assert codes==({4} if n=='R01' else {3})
 else:assert not codes
 moves=[v for v in r['logs'] if v[0]=='ajuste']
 errors=[v[2] for v in r['logs'] if v[:2]==['target',48]]
 ver=[z for z in r['logs'] if z[0]=='verdict']
 v=['','']
 if last==54:
  assert [z[2] for z in ver]==[0,1] and all(z[1]==54 for z in ver)
  v=[answers[z[3]] for z in ver]
  assert v==(['OK','Ajustar'] if key=='menor_A' else ['OK','OK']),key
  if errors:assert abs(errors[-1])<.1
 else:assert not ver
 if n in ['mecanica','inverso','nominal','centro','vertical'] or n.startswith(('par','releitura','pos','neg')):assert last==54
 if n.startswith('par') and cam==1:assert len(moves)==6 and .083<errors[-1]<.085
 if n.startswith('releitura'):assert r['antes']==r['depois'] and not moves
 if n=='controle':assert last==[37,48][cam]
 if n in ('acoplado','reverso','branco') or n.startswith('R20'):assert last==13
 if n=='R01':assert last==46
 tot[last]+=1
 summary.append([n,letter,last,next(iter(codes),''),len(moves),fmt(errors[0]) if errors else '',fmt(errors[-1]) if errors else '',*v,*map(fmt,r['moves'][-1]),' '.join(map(str,r['steps']))])
 for i,row in enumerate(r['moves']):motion.append([n,letter,i,*map(fmt,row)])
assert tot=={54:67,13:12,46:2,48:2,37:1},tot
for s in ['pp','pn','np','nn']:
 runs=[data[m+s+'_'+cam] for m in ('par','releitura') for cam in 'AB']
 assert all(a['depois']==b['antes'] for a,b in zip(runs,runs[1:]))
 for a in runs:assert a['antes'][1-a['cam']]==a['depois'][1-a['cam']]
 with (p/('par_'+s+'.csv')).open() as f:rows=list(csv.DictReader(f))
 assert all(r['divergencias10']=='0' for r in rows)
 assert len(rows) in (15,16)
 assert [all(r[k]=='OK' for k in ('A','B','AB')) for r in rows]==[False]*(len(rows)-5)+[True]*5
 for cam in 'AB':
  g=data['fino'+s+'_'+cam]
  before=runs[-1]['depois']
  assert g['antes']==g['depois'] and before[0]==g['antes'][0]
  assert before[1][1:]==g['antes'][1][1:]
  assert g['passo']=={'pp':0,'pn':.1,'np':-.1,'nn':0}[s]
  assert abs(before[1][0]+g['passo']-g['antes'][1][0])<1e-9
  assert g['steps'][-1]==54
with (p/'refino.csv').open() as f:extra=list(csv.DictReader(f))
assert len(extra)==8
assert all([v['A'],v['B'],v['AB'],v['divergencias10']]==['OK','OK','OK','0'] for v in extra)
for filename,rows in [('resultados.csv',summary),('movimentos.csv',motion)]:
 b=io.StringIO();csv.writer(b,lineterminator='\n').writerows(rows)
 if pack:(p/filename).write_text(b.getvalue())
 else:assert (p/filename).read_text()==b.getvalue()
if pack:ev.write_bytes(base64.encodebytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0)))
print('27. Percursos por etapa final',dict(tot),'· 8 releituras com OK em A e B, sem correção adicional')
