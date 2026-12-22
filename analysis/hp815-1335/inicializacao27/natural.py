from bateria_inicio import *
def test(t):
 n,z=t
 return [n,*trial(z.reshape(-1,3),cam=None,route='assistente')]
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool,open('natural.csv','w') as h:
  w=csv.writer(h)
  w.writerow(['perfil']+next(csv.reader(open('inicio.csv')))[3:])
  for r in pool.map(test,[('HP',a.astype('u1'))]+[(f'R03_{m}_{d}_{b}',raster(d,b,m)) for m in ('con','ideal') for d in (600,1200,2400) for b in (.035,.06,.12)]):w.writerow(r)
