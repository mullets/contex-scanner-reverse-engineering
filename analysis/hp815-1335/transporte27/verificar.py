from pathlib import Path
import csv,ast,collections
def rows(name):
 with Path(__file__).with_name(name+'.csv').open() as f:return list(csv.DictReader(f))
t,q,o,b=map(rows,['testes','quadros','origem','io'])
assert len(t)==12 and len(q)==181 and len(o)==543 and len(b)==377
for test in t:
 name=test['perfil']
 assert test['pc']=='0x800000'
 assert test['sha256']=='ca92381c504c11322860f151a1ddfbeb1d4cf4003499e0a970d10087879bdc9a'
 subset=[r for r in q if r['perfil']==name]
 assert len(subset)==int(test['quadros'])
 for r in subset:
  assert r['blocoA']=='0'
  writes=[(x['pc'],int(x['valor'])) for x in o if x['perfil']==name and x['quadro']==r['quadro']]
  assert writes==[('0x100199c8',4294967295),('0x10019e9f',0),('0x1001a105',0)]
 if name in ['R03','HP','R03_FW']:
  assert test['etapas']=='[11, 12, 14, 15, 17]' and '0x1000cda9' in test['logs']
  assert all(r['inicioAtivoA']=='676' and r['SWUa1']=='-1.0' for r in subset)
  assert all(c[4]==0 and c[-1]==64 for c in ast.literal_eval(test['comparacoes']))
  assert [x[2] for x in ast.literal_eval(test['logs'])[-2][1]]==['00','00']
for r in b:
 c=bytes.fromhex(r['cdb'])
 assert int.from_bytes(c[6:9],'big')==int(r['residual'])+int(r['recebido'])
print(len(t),len(q),len(o),collections.Counter(i['cdb'] for i in b))
