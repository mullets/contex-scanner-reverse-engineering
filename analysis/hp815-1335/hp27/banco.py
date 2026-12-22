from motor import trial
from replay import *
import json
def cases():
 for c in [3,1]:
  for fill in [0,165,255]:
   for blur in [.05,.06]:
    yield f'R03_{blur}_{c}_{fill}',raster(1200,blur,'con')[:,:c].copy(),fill,'model'
  yield f'HP_{c}',a.reshape(-1,3)[:,:c].copy(),0,'replay'
  yield f'zero_{c}',np.zeros((21360,c),'u1'),0,'replay'
 for d in [1523,1527]:
  for name,(x,l) in Capture(d).parts.items():
   yield f'{d}_{name}',x.reshape(-1,x.shape[-1]).copy(),0,'replay'
 for b in [.05,.06]:
  for d in (1523,1527):
   gain=Capture(d).parts["Oscil_adjust.con"][0].reshape(-1,3).astype(float)
   seq=[np.clip(np.rint(raster(1200,b,"con",dy=y)*gain/237),0,255).astype("u1") for y in np.arange(35)*25.4/421]
   yield f"mov_{b}_{d}",seq[0].copy(),0,"model",seq
 for shift in (-30,-1,1,30):
  x=raster(1200,.05,'con')
  yield f"split_{shift}",x,0,"model",None,shift
def test(z):
 n,x,fill,policy=z[:4]
 shift=z[5] if len(z)>5 else 0
 r=trial(x,sequence=z[4] if len(z)>4 else None,fill=fill,policy=policy,lengths=(x.size//2+3*shift,x.size//2-3*shift,0,0))
 a=r[0]; a.update(steps=r[3],pc=r[7],sha=r[13],logs=r[10],origin=r[2][1],gates=r[2][3],checks=r[12])
 print(n,r[3],r[7],len(a['images']),len(a['transport']),flush=True)
 return n,a
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:
  results=dict(pool.map(test,cases()))
 from arquivo import save
 save(results)
