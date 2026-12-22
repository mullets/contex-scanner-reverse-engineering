"""Sensibilidade após o ajuste. Perturbações de B em mm no plano da imagem."""
import continuar11 as c
from concurrent.futures import ProcessPoolExecutor
import csv
c.refino=True
def run(job):
 side,x,y=job
 a=c.work((side,421),(x,y))[0]
 return [x,y,*a]
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool,open('folga11.csv','w') as f:
  w=csv.writer(f);w.writerow('delta_x delta_y serie ppi modelo pc A B erroY residuo repetir tentativas criterio capturas comandos'.split())
  for r in pool.map(run,[(side,x,y) for side in ('pp','pn','np','nn') for x in (-.025,.025) for y in (-.025,.025)]):
   w.writerow(r);f.flush()
