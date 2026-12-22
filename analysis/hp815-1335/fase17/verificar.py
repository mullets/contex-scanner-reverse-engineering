from pathlib import Path
from ast import literal_eval
import csv
def rows(n):
 with Path(__file__).with_name(n+'.csv').open() as f:return list(csv.DictReader(f))
t,o,q,d,l,c=[rows(i) for i in ['testes','origem','quadros','decisao','limites','controle']]
assert list(map(len,[t,o,q,d,l,c]))==[25,1161,387,30,419,6]
assert all(x['blocoA']=='0' for x in q)
for i in range(0,len(o),3):
 assert [(x['pc'],int(x['valor'])) for x in o[i:i+3]]==[('0x100199c8',4294967295),('0x10019e9f',0),('0x1001a105',0)]
for x in t:
 assert x['pc']=='0x800000' and '0x1000cd7a' not in x['logs']
 assert x['sha256']=='ca92381c504c11322860f151a1ddfbeb1d4cf4003499e0a970d10087879bdc9a'
 events=literal_eval(x['logs'])
 assert [z[1] for z in events if z[0]=='0x1000b021']==literal_eval(x['etapas'])
 checks=literal_eval(x['comparacoes'])
 assert len(checks)==int(x['quadros']) and all(v[0]==v[4]==0 and v[-1]==64 for v in checks)
 if 17 in literal_eval(x['etapas']):
  assert sum(v[1]=='0x10034838' for v in events)==2
  assert ['0x1000cda9',2,0] in events
  assert ['0x1000cc64',0,0] in events and ['0x1000cc64',1,0] in events
assert all(x['sw0']=='-1.0' and x['sw1']=='-1.0' and x['faixa']=='0' for x in d)
assert sum(x['focoOK']=='1' for x in d)==4
print('OK')
v,e,s,m=[rows(i) for i in ['varredura','extra','triagem','optica']]
assert (len(v),len(e),len(s),len(m))==(17,10,6,17)
assert all(x['retorno9']=='1' and x['divergencias10']=='0' for x in m)
for group,key in [(v,'decisao'),(e,'logs'),(s,'sondas')]:
 for x in group:
  assert '0x1000cd7a' not in x[key]
  assert ('0x1000cda9' in x[key])==(17 in literal_eval(x['etapas']))
print('Chegaram a 17', [sum(17 in literal_eval(x['etapas']) for x in g) for g in (t,e,v,s)])
