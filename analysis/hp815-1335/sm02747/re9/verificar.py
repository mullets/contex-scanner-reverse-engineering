"""Coerência dos resultados dos testes 9 e 10, sem depender dos originais."""
import csv,hashlib,json
from pathlib import Path
if not __debug__: raise RuntimeError('Executar sem -O')
here=Path(__file__).resolve().parent
def read(n):
 with (here/n).open() as f:return list(csv.DictReader(f))
a,b=read('teste09.csv'),read('teste10.csv')
assert len(a)==len(b)==192
hs={f:h for h,f in map(str.split,(here/'hashes.txt').read_text().splitlines())}
assert hashlib.sha256((here/'geometrias.json').read_bytes()).hexdigest()==hs['geometrias.json']
assert hs['CAMP_HP815_4200_Contex_R24.pdf']=='aac64ad8245aef630ee2dbbcbf2d4db0b5b9c59af5634afeaf98647dbec6ba23'
assert hs['CAMP_HP815_4200_Contex_R23.pdf']=='a548a0ea17c3bf39b8475c43bd713e56cb5805920b0f4c545f21d4c55dbf3234'
def key(t):
 return tuple(t[k] for k in ('serie','perfil','y_mm','dpi','sigma_mm','ampliacao_B'))
assert len(set(map(key,a)))==len(a) and list(map(key,a))==list(map(key,b))
assert all(int(t['ordenadas'])==21360 and int(t['divergencias'])==0 and len(bytes.fromhex(t['sha256_linha']))==32 for t in b)
def ok(t):return all(t[n]=='OK' for n in ['aval_A','aval_B','aval_AB'])
for t in a:
 for val,status,lim in [('foco_A','aval_A',.7),('foco_B','aval_B',.7),('transicao','aval_AB',.8)]:
  if t[val]:
   assert t[status]==('OK' if float(t[val])>=lim-.005 else 'Failed')
  else:
   assert t[status]=='sem_medida'
step=[t for t in a if t['serie'].startswith('foco_')]
assert [ok(t) for t in step]==[False]*10+[True]*5
width=[t for t in a if t['serie'].startswith('largura_')]
assert [ok(t) for t in width]==[False]+[True]*6
assert all(t['retorno']=='0' for t in a if t['serie']=='controle')
assert sum(t['serie']=='independente' for t in a)==120
assert sum(t['serie'].startswith('fino_') for t in a)==32
for t in a:
 if (t['serie'],t['dpi'],t['sigma_mm'])==('independente','1200','0.05'):
  print(t['perfil'],t['y_mm'],t['aval_A'],t['aval_B'],t['aval_AB'])
  assert ok(t)==(t['perfil']=='R01')
  if t['perfil'] in ('R20','R23','R24'):assert t['retorno']=='0'
by={key(t):t['sha256_linha'] for t in b}
for k,h in by.items():
 if k[1]=='R20' and k[2] in ('528','560'):
  assert h==by[(k[0],'R23',*k[2:])]==by[(k[0],'R24',*k[2:])]
assert sum(k[1]=='R20' and k[2] in ('528','560') for k in by)==40
for zoom in ('1','1.0006'):
 assert len({h for k,h in by.items() if k[0]=='faixa_IT8' and k[-1]==zoom})==3
for side in ('pp','pn','np','nn'):
 rows=[t for t in a if t['serie']=='fino_'+side]
 assert len(rows)==8
 for t in rows:
  if t['perfil'] in ('R01','R03'):assert ok(t)
  else:assert t['retorno']=='0'
  if t['perfil']=='R03':assert (t['foco_A'],t['foco_B'],t['transicao'])==('0.7','0.7','1.0')
print('09 e 10',len(a),'perfis',sum(int(t['ordenadas']) for t in b),'ordenadas')
