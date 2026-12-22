"""Verifica os dois CSVs do ensaio de três provas."""
from pathlib import Path
import csv,hashlib,itertools
if not __debug__: raise RuntimeError('Executar sem -O')
base=Path(__file__).resolve().parent
def load(name):
 with (base/name).open() as f: return list(csv.DictReader(f))
a,b=load('teste09.csv'),load('teste10.csv')
assert len(a)==len(b)==102
hashes={n:h for h,n in map(str.split,(base/'hashes.txt').read_text().splitlines())}
assert hashes['geometrias.json']==hashlib.sha256((base/'geometrias.json').read_bytes()).hexdigest()
def key(t):
 return t['serie'],t['cenario'],(t['perfil'],t['y_mm'])
def ok(t):
 return all(t[n]=='OK' for n in ('aval_A','aval_B','aval_AB'))
targets=[('R01','120'),('R03','60'),('R24','528'),('R24','560')]
cases=['nominal','desfoque','B','impressao','emenda']
states=['base','pp','pn','np','nn']
assert set(map(key,a[:-2]))==set(itertools.product(states,cases,targets))
assert [t['perfil'] for t in a[-2:]]==['uniforme','nulo']
for t,v in zip(a,b):
 assert list(t.values())[:7]==list(v.values())[:7]
 assert int(v['ordenadas'])==21360 and int(v['divergencias'])==0
 assert len(bytes.fromhex(v['sha256_linha']))==32
 for val,status,lim in [('foco_A','aval_A',.7),('foco_B','aval_B',.7),('transicao','aval_AB',.8)]:
  if t[val]:
   assert t[status]==('OK' if float(t[val])>=lim-.005 else 'Failed')
  else:assert t[status]=='sem_medida'
 if t['cenario']=='nominal':
  assert ok(t)==(t['perfil']=='R01' or (t['perfil']=='R03' and t['serie']!='base'))
  if t['perfil']=='R24':assert t['retorno']=='0'
 if t['serie']=='controle': assert t['retorno']=='0'
for target in targets:
 for case in cases:
  rows=[t for t in a if key(t)[1:]==(case,target)]
  assert len(rows)==5
  expect={'R01':[5,5,0,5,0],'R03':[4,0,0,0,5],'R24':[0,0,0,0,0]}
  assert sum(map(ok,rows))==expect[target[0]][cases.index(case)]
  if target[0]=='R24':assert all(t['retorno']=='0' for t in rows)
  print(*target,case,'base',ok(rows[0]),'ajustados OK',sum(map(ok,rows[1:])),'sem medida',sum(t['retorno']=='0' for t in rows))
print(len(a),'perfis',len(b)*21360,'ordenadas')
