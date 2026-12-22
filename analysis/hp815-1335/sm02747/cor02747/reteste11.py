import continuar11 as c
from grade11 import *
from pathlib import Path
c.refino=True
def get_sheet(s):
 if s in ('R01','R03'):
  p,h=sheets[s];p=Path('..')/p
 else:
  p=Path('../alvo')/('CAMP_HP815_4200_Contex_'+s+'.pdf')
  h={'R23':'a548a0ea17c3bf39b8475c43bd713e56cb5805920b0f4c545f21d4c55dbf3234','R24':'aac64ad8245aef630ee2dbbcbf2d4db0b5b9c59af5634afeaf98647dbec6ba23'}[s]
 assert hashlib.sha256(p.read_bytes()).hexdigest()==h
 return str(p),h
def run(job):
 rev,d,kind=job
 p,h=get_sheet(rev)
 if kind in ('pp','pn','np','nn'):
  c.sheets['R20']=(p,h)
  v=c.work((kind,d))[0]
  return [rev,d,kind,*v[3:11]]
 with fitz.open(p) as doc:z=pair(doc,d)
 if kind=='reserva':z[0][:]=255
 if kind=='branco':z=[np.full_like(t,255) for t in z]
 if kind=='comprimido':z=[(60+.52*t).astype('u1') for t in z]
 t,_,__,log=simulate(d,z,limit=4)
 pc,l,r,dy,av,ad,e,again=t[-1]
 ok=pc=='0x1ace' and '0x765d' not in log and l>=2 and r>=2 and abs(dy)<=1 and abs(e)<=.75 and not again
 return [rev,d,kind,pc,l,r,dy,e,again,len(t),int(ok)]
if __name__=='__main__':
 jobs=[(s,d,k) for s in ('R03','R01','R23','R24') for d in (200,300,400,421,600) for k in (['nominal'] if s in ('R03','R01') else ['pp','pn','np','nn','nominal','comprimido','reserva','branco'])]
 with ProcessPoolExecutor(3) as pool,open('reteste11.csv','w') as f:
  w=csv.writer(f);w.writerow('rev dpi caso pc A B erroY residuo repetir tentativas criterio'.split())
  for row in pool.map(run,jobs):w.writerow(row);f.flush()
