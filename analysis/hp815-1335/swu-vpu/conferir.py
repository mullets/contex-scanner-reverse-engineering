from csv import DictReader
from ast import literal_eval as parse
def load(name):
 with open(name+'.csv') as f:return list(DictReader(f))
runs,fields,controls,scale,vpu=map(load,['percurso','campos','controles','escala','vpu'])
assert [len(t) for t in (runs,controls,scale,vpu)]==[20,18,8,192]
assert all(r['sha256']=='ca92381c504c11322860f151a1ddfbeb1d4cf4003499e0a970d10087879bdc9a' for r in runs)
assert all(not parse(r['alteracoes_origem']) for r in runs if r['origem_experimental']=='0')
assert all('0x1000cd7a' not in r['sondas'] for r in runs)
assert [(r['modelo'],r['origem_experimental'],r['intervencoes']) for r in scale if '0x1000cd7a' in r['sondas']]==[('ideal','1','16')]
errors=[]
for r in fields:
 if r['pc']!='0x10019d5e':continue
 for cam in 'AB':
  get=lambda key:float(r[cam+key])
  if get('f0')<=0 or get('f1')<=0:continue
  for side,delta in enumerate([get('f0')-get('iniAtivo'),get('fimAtivo')-get('f1')]):
   errors.append(abs(delta*25.4/(.7*float(r['ppi']))-get('sw'+str(side))))
for profile in ('HP','R03'):
 rows=[r for r in controls if r['perfil']==profile]
 std=rows[0]
 assert std['Asw0']==std['Bsw0']=='-1.0'
 assert all([r[k] for k in ('Asw0','Asw1','Bsw0','Bsw1')]==[rows[1][k] for k in ('Asw0','Asw1','Bsw0','Bsw1')] for r in rows[2:5])
 assert rows[5]['caso']=='semA' and rows[5]['Bsw0']==rows[1]['Bsw0']
 assert rows[7]['caso']=='deslocar1' and rows[7]['Asw0']=='-1.0'
print('SWU',len(errors),max(errors),'VPU',len(vpu),max(float(r['erro']) for r in vpu))
assert max(errors)<1e-10 and max(float(r['erro']) for r in vpu)<1e-10
