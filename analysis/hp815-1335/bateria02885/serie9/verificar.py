import csv
from pathlib import Path
def read(n):
 with Path(__file__).with_name(n).open() as f:return list(csv.DictReader(f))
a,b=read('teste09.csv'),read('teste10.csv')
assert len(a)==len(b)==87
assert all(int(t['ordenadas'])==21360 and int(t['divergencias'])==0 for t in b)
def ok(t):return all(t[n]=='OK' for n in ['aval_A','aval_B','aval_AB'])
step=[t for t in a if t['serie'].startswith('foco_')]
assert [ok(t) for t in step]==[False]*10+[True]*5
assert all(t['retorno']=='0' for t in a if t['serie']=='controle')
for t in a:
 if (t['serie'],t['dpi'],t['sigma_mm'])==('independente','1200','0.05'):
  print(t['perfil'],t['y_mm'],t['aval_A'],t['aval_B'],t['aval_AB'])
  assert ok(t)==(t['perfil']=='R01')
print('09 e 10',len(a),'perfis',sum(int(t['ordenadas']) for t in b),'ordenadas')
