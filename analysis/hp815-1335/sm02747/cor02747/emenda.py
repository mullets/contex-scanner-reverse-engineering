from grade11 import *
file22=Path('../alvo/CAMP_HP815_4200_Contex_R22.pdf')
file23=Path('../alvo/CAMP_HP815_4200_Contex_R23.pdf')
assert hashlib.sha256(file23.read_bytes()).hexdigest()=='a548a0ea17c3bf39b8475c43bd713e56cb5805920b0f4c545f21d4c55dbf3234'
file20=Path('../CAMP_HP815_4200_Contex_R20.pdf')
assert hashlib.sha256(file22.read_bytes()).hexdigest()=='e1deb72563d29aceabcabddbd17ba9a03df8282dfdcb5aa39266ebd567f52420'
assert hashlib.sha256(file20.read_bytes()).hexdigest()==sheets['R20'][1]
def one(job):
 rev,d=job
 with fitz.open(file20) as a, fitz.open(file22 if rev==22 else file23) as b:
  initial=pair(a,d);new=pair(b,d)
 diff=[int((f!=g).sum()) for f,g in zip(initial,new)]
 rows=[]
 for kind in ['nominal','reserva','comprimido','branco']:
  frame=[t.copy() for t in new]
  if kind=='reserva':frame[0][:]=255
  if kind=='comprimido':frame=[(60+.52*t).astype('u1') for t in frame]
  if kind=='branco':frame=[np.full_like(t,255) for t in frame]
  steps,caps,cmds,log=simulate(d,frame,limit=4)
  pc,l,r,dy,av,ad,e,again=steps[-1]
  good=pc=='0x1ace' and '0x765d' not in log and l>=2 and r>=2 and abs(dy)<=1 and abs(e)<=.75 and not again
  rows.append([rev,d,kind,*diff,pc,l,r,dy,e,again,int(good)])
 return rows
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool,open('emenda.csv','w') as f:
  w=csv.writer(f);w.writerow('rev ppi caso dif_principal dif_reserva pc A B erroY residuo repetir criterio'.split())
  for rows in pool.map(one,[(r,d) for r in (22,23) for d in (200,300,400,421,600)]):w.writerows(rows);f.flush()
