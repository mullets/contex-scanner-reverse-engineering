"""Confere consistência das tabelas sem usar programas do scanner."""
import csv,json,math,hashlib
from pathlib import Path
if not __debug__: raise RuntimeError('Use o interpretador sem -O')
def read(p):
 with open(p,newline='') as f:return list(csv.DictReader(f))
assert hashlib.sha256(Path('../alvo/CAMP_HP815_4200_Contex_R24.pdf').read_bytes()).hexdigest()=='aac64ad8245aef630ee2dbbcbf2d4db0b5b9c59af5634afeaf98647dbec6ba23'
r=read('marcador.csv');q=read('refino.csv')
assert len(r)==18 and len(q)==144
assert len({(x['rev'],x['serie'],x['linhas'],x['dx'],x['caso']) for x in q})==144
for x in r+q:
 rev=int(x['rev'])
 ok=x['caso']!='branco' and (rev>20 or (rev==20 and x['caso']=='nominal'))
 assert int(x['ramo_440185'])==ok
 if ok:
  assert x['versao']=='2' and x['ref']=='IT8DATA.it8'
  assert [float(x[a]) for a in 'Lw aw bw Lb ab bb'.split()]==[95,0,0,21,0,0]
main=read('cor.csv')+read('cor24.csv')
m=json.load(open('matrizes.json'))+json.load(open('mat24.json'))
assert len(main)==93 and len(m)==18
assert len({(x['rev'],x['gamma'],x['modo']) for x in m})==18
for x in m:
 assert x['guardas_invalidas']==0 and x['leituras']==302
 assert x['pc']==('0x4416b1' if x['modo']=='NTSC' else '0x4417ee')
 for row in x['matriz']:
  assert abs(sum(row)-1)<1e-7 and all(-2<=n<=2 for n in row)
for x in main:
 rev=int(x['rev']);g=float(x['expoente']);mode=x['modo']
 if rev==20:assert x['caso']=='inicial' and x['localizacao']=='0x440dd6' and not x['pc_matriz'];continue
 assert rev in (22,23,24)
 if x['localizacao']!='0x440d54':
  assert x['localizacao']=='0x440dd6' and x['caso'] in ('matriz_faixa','matriz_60a190') and not x['limite20'];continue
 assert x['retorno']=='1'
 ok=float(x['ale_verificacao'])<=20
 assert int(x['limite20'])==ok
 assert x['pc_ale']==({'NTSC':['0x43f4e9','0x43f516'],'sRGB':['0x43f593','0x43f5e0']}[mode][int(ok)])
 if x['caso']=='com_matriz':assert ok==(g>1)
for r in (22,23,24):
 z=[x for x in main if int(x['rev'])==r and x['caso']=='com_matriz']
 assert len(z)==6 and sum(int(x['limite20']) for x in z)==4
for f,num in [('emenda.csv',40),('reteste11.csv',90)]:
 v=read(f);assert len(v)==num
 for x in v:
  assert int(x['criterio'])==(x['caso']!='branco' and int(x['rev'][1:] if f.startswith('reteste') else x['rev'])>20)
  if f.startswith('emenda'):assert x['dif_principal']==x['dif_reserva']=='0'
  if int(x['criterio']):assert x['pc']=='0x1ace' and min(int(x[k]) for k in ('A','B'))>=2 and abs(float(x['erroY']))<=1 and abs(float(x['residuo']))<=.75 and x['repetir']=='0'
print('Marcador e assistente, 18 controles e 144 com ajuste. Cor, 18 matrizes e 93 registros. Emenda, 130 casos.')
