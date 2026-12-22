from pathlib import Path
import json,csv
p=Path(__file__).parent
a,b=[list(csv.DictReader((p/n).open())) for n in ('teste11.csv','ajuste11.csv')]
trace=[json.loads(line) for line in (p/'rastros11.jsonl').read_text().splitlines()]
assert len(a)==len(trace)==85 and len(b)==60
assert len(set(tuple(r.values()) for r in a))==85
assert len(set(tuple(r.values()) for r in b))==60
for v,t in zip(a,trace):
 assert list(v.values())[:5]==list(map(str,t['caso']))
 assert len(t['capturas'])==int(v['capturas'])==t['log'].count('0x7160')
 assert v['pc']==t['decisoes'][-1][0]
 if v['folha'] in ('R03','R01','branco'):
  assert int(v['criterio'])==0 and v['pc']=='0x1d0a' and v['reserva']=='1'
 if v['folha']=='sem_diagonais':
  assert '0x765d' in t['log'] and v['criterio']=='0'
 if v['folha'] in ('R20','reserva','desfoque') and v['dx_px']==v['dy_px']=='0':
  assert v['criterio']=='1' and float(v['residuo_px'])==float(v['erroY_px'])==0
  assert v['marcas_A']==v['marcas_B']==('2' if v['folha']=='reserva' else '3')
assert sum(int(r['criterio']) for r in a if int(r['realimentacao']))==7
assert all(v['pc']=='0x1ace' and v['criterio']=='1' and v['repetir']=='0' and float(v['residuo'])==0 and float(v['erroY'])==0 for v in b)
assert sum(v['tentativas']=='2' for v in b)==15
print('85 leituras e controles. Mais 60 ensaios com FF/01 de limites estreitos. Registros coerentes.')
def read(n):
 with (p/n).open() as f:return list(csv.DictReader(f))
c=read('continuar11.csv');f=read('refino11.csv');g=read('folga11.csv')
assert len(c)==60 and len(f)==20 and len(g)==16
for entries in (c,f):
 assert len(set((x['serie'],x['ppi'],x['modelo']) for x in entries))==len(entries)
for x in c+f+g:
 assert x['A']==x['B']=='3'
 if x['criterio']=='1':
  assert x['pc']=='0x1ace' and x['repetir']=='0' and abs(float(x['erroY']))<=1 and abs(float(x['residuo']))<=.75
assert [sum(int(x['criterio']) for x in c if x['modelo']==m) for m in '023']==[0,5,19]
assert [(x['serie'],x['ppi']) for x in c if x['modelo']=='3' and not int(x['criterio'])]==[('np','600')]
assert all(int(x['criterio']) for x in f+g)
assert len({(x['serie'],x['delta_x'],x['delta_y']) for x in g})==16
print('Teste 11 após o 27. 19/20 antes do refino, 20/20 depois, mais 16/16 com perturbações.')
