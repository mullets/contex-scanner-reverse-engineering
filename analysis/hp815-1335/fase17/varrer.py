from avanco import trial
from perfis import raster,csv,ProcessPoolExecutor
def job(t):
 dy,blur=t
 z=raster(1200,blur,"con",dy=dy)
 r=trial(z,optical=True)
 logs=r[10]
 assert r[7]=='0x800000' and all(k[0]==k[4]==0 for k in r[12])
 return [60+dy,blur,r[3],r[8],r[6],len(r[12]),[v[2:] for v in logs if v[0]=='metrics'],[v for v in logs if v[0] in ['0x1000cda9','0x1000cd7a','botao']],r[13]]
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool,open("fase17/varredura.csv","w") as f:
  w=csv.writer(f);w.writerow('altura_mm sigma_mm etapas pedido codigos comparacoes medidas decisao sha'.split())
  for row in pool.map(job,[(k,.05) for k in [-6,-3,-1,-.35,0,.35,1,3,6]]+[(0,k) for k in (.045,.0525,.055,.0575,.095,.1,.11,.12)]):
   print(row[:6],flush=True);w.writerow(row);f.flush()
