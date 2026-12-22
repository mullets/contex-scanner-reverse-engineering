from grade11 import *
def worker(job):
 d,limit,x,y,feedback=job
 doc=fitz.open(sheets['R20'][0])
 t,c,s,l=simulate(d,pair(doc,d),x,y,feedback,limit)
 pc,left,right,vert,_,__,e,retry=t[-1]
 ok=(pc=='0x1ace' and left==right==3 and '0x765d' not in l and abs(vert)<=1 and abs(e)<=.75 and retry==0)
 return [*job,pc,len(t),str(c[:3]),str(s[:2]),vert,e,retry,int(ok)]
if __name__=='__main__':
 jobs=[(d,lim,x,y,int(bool(x or y))*2) for d in (421,400,200,300,600) for lim in (4,1) for x,y in [(0,0),(-2,0),(2,0),(0,-2),(0,2),(2,2)]]
 with ProcessPoolExecutor(4) as pool,open('ajuste11.csv','w') as f:
  w=csv.writer(f);w.writerow('ppi limite dx dy modelo pc tentativas capturas_iniciais envios_iniciais erroY residuo repetir criterio'.split())
  for r in pool.map(worker,jobs):w.writerow(r);f.flush()
