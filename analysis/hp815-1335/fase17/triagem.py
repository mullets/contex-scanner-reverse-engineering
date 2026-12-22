from perfis import *
from avanco import trial
def job(t):
 sigma,low,high=t
 x=raster(1200,sigma,"con")
 z=np.rint((x.astype(float)-45)*(high-low)/150+low).clip(0,255).astype('u1')
 r=trial(z,optical=True)
 assert r[7]=='0x800000' and all(k[0]==k[4]==0 for k in r[12])
 return [*t,r[3],r[6],[i for i in r[10] if i[0] in ['triagem','metrics','0x1000cda9','0x1000cd7a']],r[-1]]
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool,open('fase17/triagem.csv','w') as f:
  w=csv.writer(f);w.writerow('sigma escuro claro etapas codigos sondas sha'.split())
  for row in pool.map(job,[(.12,45,195),(.11,45,195),(.12,15,240),(.12,30,225),(.05,45,195),(.05,47,148)]):
   print(row[:-1],flush=True);w.writerow(row)
