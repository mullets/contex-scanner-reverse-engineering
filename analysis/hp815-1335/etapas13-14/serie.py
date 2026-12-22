from fluxo import trial,np
from audit import raster,a,csv,ProcessPoolExecutor
def run(t):
 name,z,s=t
 return [name,s,*trial(z.reshape(-1,3),sensor=s)]
if __name__=='__main__':
 x=raster(1200,.06,'con')
 cases=[('R03',x,0),('R03',x,8),('R03_blur',raster(1200,.12,'con'),0),('HP',a.astype('u1'),0),('papel',np.where(x>0,195,0).astype('u1'),0)]+[(str(i),np.full_like(x,i),0) for i in (0,128,255)]
 with ProcessPoolExecutor(3) as pool,open('serie.csv','w') as h:
  w=csv.writer(h);w.writerow('perfil byte6 etapas contador diagnosticos pc solicitada comandos sondas leituras'.split())
  for r in pool.map(run,cases):w.writerow(r);h.flush()
