from banco import cases,ProcessPoolExecutor,csv
from avanco import trial
def job(t):
 name,x,n=t
 try:
  r=trial(x,optical=name.startswith('R03_FW'))
  return [name,r[3],r[7],r[8],[i for i in r[10] if i[0]!='triagem'],r[-1]]
 except Exception as e:return [name,str(e)]
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool,open('fase17/extra.csv','w') as f:
  w=csv.writer(f);w.writerow('perfil etapas pc pedido logs sha'.split())
  for k in pool.map(job,[t for t in cases() if t[0].endswith(('.03','.04','.12','.con'))]):
   print(k[:4],flush=True);w.writerow(k)
