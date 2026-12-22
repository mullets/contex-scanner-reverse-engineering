from bateria_inicio import cases,csv,ProcessPoolExecutor
from agenda import trial
import numpy as np
def run(t):
 n,z=t
 return [n,*trial(z.reshape(-1,3))]
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool,open('ciclos.csv','w') as h:
  w=csv.writer(h);w.writerow('perfil pc proximaEtapa avaliacoes comparacoes chegouA8B0 eventos'.split())
  for r in pool.map(run,[t for t in cases() if not t[0].startswith('controle')]+[('branco',np.full((21360,3),255,'u1')),('zero',np.zeros((21360,3),'u1'))]):
   w.writerow(r);h.flush()
