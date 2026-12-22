from arquivo import *
import csv
p=Path(__file__).parent
d=json.loads(gzip.decompress(base64.decodebytes((p/'ramos.json.gz.b64').read_bytes())))
assert len(d)==18
with (p/'ramos.csv').open('w') as f,(p/'marcas.csv').open('w') as g:
 w=csv.writer(f);m=csv.writer(g)
 w.writerow('caso etapas cameraSelecionada retorno ultimoPedido estadoA estadoB testesDeIndice parEsquerdoB parDireitoB mmB decisaoB'.split())
 m.writerow('caso ciclo pc deslocamento indice alvo capacidade byteIndice byteAlvo ZF64'.split())
 for n,r in d.items():
  assert r['sha']=='ca92381c504c11322860f151a1ddfbeb1d4cf4003499e0a970d10087879bdc9a'
  root='HP_3' if n.startswith('HP') else 'R03_0.05_3_0'
  suffix=n[len(root)+1:]
  b=d[root+'_B']
  z=r['marks'];assert z and len(r['checks'])>0
  for row in z:m.writerow([n,*row])
  if suffix in ('B','A_escura_1'):
   assert r['turns'][0][-2:]==[5,1]
   assert z[2][1]=='0x1001a602' and z[2][3]==10680 and z[4][1]=='0x1001a774'
   assert r['late'] and all(t[-1]=='0x1001dddd' and t[4:6]==([12691,19476] if root=='HP_3' else [12688,19478]) for t in r['late'])
  else:
   assert all(e[4]==0 and e[6]==64 for e in r['checks'])
   assert z[2][1]=='0x1001a89e' and z[2][3]==0 and z[2][5:]==[100785,0,4,64]
   assert all(t[4:6]==[-1,-1] for t in r['late'])
  if suffix.startswith('46_'):
   cam=int(n[-2]);hp=root=='HP_3'
   assert r['fin'][3]==cam and r['fin'][1]==0
   assert r['steps']==[1,2,3,4,5,6,11,12,14,15,17]+([43,44] if hp else [46])
   assert r['events'][-16:]==[r['events'][-1]]*16
   cmd=9 if hp else int(n[-1])+1
   assert r['events'][-1][0]==cmd and r['events'][-1][1+cam]==2*cmd
   assert r['checks'][0][1]==676 and z[2][4]==2378
   assert r['images'][0][2]==load()[root]['images'][0][2]
   assert r['images'][0][2]==d[root+'_46_00']['images'][0][2]
  else:
   cam=''
   assert r['steps'][-1]==13
   if suffix.startswith('A_escura'):assert r['inputs'][1]==b['inputs'][1]
   if suffix=='mesmo_B_em_A':assert r['inputs'][0]==b['inputs'][1]
  v=r['late'][0] if r['late'] else ['']*14
  w.writerow([n,' '.join(map(str,r['steps'])),cam,r['fin'][0],*r['events'][-1],len(r['checks']),*v[4:6],v[8],v[-1]])
print(len(d),'casos',sum(len(t['checks']) for t in d.values()),'verificações de índice')
