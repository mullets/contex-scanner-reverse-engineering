from validar import trial,np
from audit import raster,a,csv,ProcessPoolExecutor
def run(t):
 name,z,s=t
 return [name,s,*trial(z.reshape(-1,3),status=s)]
if __name__=='__main__':
 x=raster(1200,.06,'con')
 cases=[('R03',x,48),('HP',a.astype('u1'),48),('R03',x,16),('R03_blur',raster(1200,.12,'con'),48),('papel',np.where(x>0,195,0).astype('u1'),48),('255',np.full_like(x,255),48),('R03_ideal',raster(1200,.06,'ideal'),48),('R03_nitida',raster(1200,.035,'con'),48)]
 with ProcessPoolExecutor(2) as pool,open('percurso.csv','w') as h:
  w=csv.writer(h);w.writerow('perfil byte1_15 etapas foco contador diagnosticos pc solicitada comandos sondas leituras'.split())
  for r in pool.map(run,cases):w.writerow(r);h.flush()
