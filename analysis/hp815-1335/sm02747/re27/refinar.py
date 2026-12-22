"""Um passo de centralização comparativa após o OK do assistente."""
from par import *
def run(side):
 prior=json.loads((here/('releitura'+side+'_B.json')).read_text())
 a,b=[v[5]-v[6] for v in prior['logs'] if v[0]=='verdict']
 pair=prior['depois']
 dx=0.1*int(np.sign(b-a)) if abs(b-a)>.5 else 0.
 pair[1][0]+=dx
 rows=[]
 for cam in (0,1):
  name='fino'+side
  bench=Par(pair,cam,False)
  rgb=bench.capture();g=bench.focus()
  p={14:np.full_like(rgb,195),40:np.full_like(rgb,195),15:g,42:g,43:g,44:g,45:g}
  r=registrar(name,cam,rgb,bench,False,p,False)
  r.update(antes=pair,depois=pair,diferenca=b-a,passo=dx)
  (here/(name+'_'+'AB'[cam]+'.json')).write_text(json.dumps(r,default=int,separators=(',',':')))
  rows.append([side,'AB'[cam],b-a,dx,*measure(pair)])
 return rows
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool,(here/'refino.csv').open('w') as f:
  w=csv.writer(f);w.writerow('serie camera diferenca passo_mm focoA A focoB B transicao AB divergencias10'.split())
  for rows in pool.map(run,['pp','pn','np','nn']):w.writerows(rows);f.flush()
