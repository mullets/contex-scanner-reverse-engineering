from banco import *
from arquivo import load
import csv
db=load()
with open('exe27/controle.csv','w') as f:
 w=csv.writer(f);w.writerow('caso token posicao etapas leituras primeira_ativa origem'.split())
 for n,x,_,policy in [z for z in cases() if z[0] in ('R03_0.05_3_0','HP_3')]:
  for token,index in [(1,10),(0x1234,0),(0x1234,10)]:
   r=trial(x,policy=policy,token=token,index=index)
   compare=json.loads(json.dumps([r[3],r[12],r[0]['transport']],default=int))
   assert compare==[db[n][k] for k in ('steps','checks','transport')]
   assert any(l[0]=='0x1000cda9' for l in r[10])
   w.writerow([n,token,index,' '.join(map(str,r[3])),len(r[0]['images']),r[12][0][1],r[12][0][0]])
