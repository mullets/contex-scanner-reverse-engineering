from replay import *
from motor import trial
import json,traceback
def cases():
 for d in (1523,1527):
  for name,(x,l) in Capture(d).parts.items():
   yield str(d)+'_'+name,x.reshape(-1,x.shape[-1]),'padrao'
 for c in [3,1]:
  for b in [.05,.06]:
   for last in [10003,10033]:
    x=raster(1200,b,'con')[:,:c].copy()
    x[:676]=0;x[9714:10680+966]=0;x[10681+last:]=0
    name=f'R03_{c}_{b}_{last}'
    yield name,x,'padrao'
    yield name+"_camB",x,"camB"
    if c==3:yield name+'_long',x,'long'
    if last in (10003,10033):
     y=x.copy();y[:10680]=0
     yield name+'_semA',y,'padrao'
  yield 'HP_'+str(c),a.reshape(-1,3)[:,:c].copy(),'padrao'
  yield 'zero_'+str(c),np.zeros((21360,c),'u1'),'padrao'
 for last in range(10004,10033):
  x=raster(1200,.05,"con")
  x[:11646]=0;x[10681+last:]=0
  yield f"varredura_{last}_semA",x,"padrao"
def run(case):
 name,x,route=case
 try:
  r=trial(x,cam=int(route=="camB"),route=route,lengths=(x.size//2,)*2+(0,0))
  bus,orig,m,g=r[2]
  out=dict(steps=r[3],pc=r[7],diag=r[6],events=r[9],logs=r[10],gates=g,orig=orig,modes=m,bus=bus,checks=r[12],sha=r[13])
  print(name,r[3],r[7],[k for k in r[10] if k[0]=='metrics'],flush=True)
  return name,out
 except Exception:
  traceback.print_exc();return name,None
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:
  results=dict(pool.map(run,cases()))
 Path('dumps27/trace.json').write_text(json.dumps(results,default=int))
 assert all(results.values())
