"""Testa no PDF etiquetado o seletor 2,2, a aplicação transposta e o intervalo do papel."""
from portas import *
import preparar
def ensaiar(caso):
 base=preparar.LUT
 args=grupos(424,curva='papel' if caso=='papel_icc' else 'srgb',pdf=icc,branco='FA02')[0]
 info={}
 modo22=(caso in ('primeira22','fixa22'))
 g22=gamma.run(gamma.rows[12])[1] if modo22 else None
 original=ensaio.projetar_luz
 tr=[]
 def luz(*v):
  f=original(*v)
  if v[3]:return f
  def ler(*a,**kw):
   aplica=modo22 and (not tr or caso=='fixa22')
   tr.append(2.2 if aplica else 1.)
   preparar.LUT=np.frombuffer(g22,'u1') if aplica else base
   try:return f(*a,**kw)
   finally:preparar.LUT=base
  return ler
 def adaptar(k,cmd,y,q):
  q0=tuple(int(i)for i in q.ravel())
  if caso=='fixa22':
   reg=gamma.rows[k+1].copy()
   for campo in ('gamma','SEND03_sha256'):reg[campo]=gamma.rows[12][campo]
   reg['WB0107']=struct.pack('>9h',*q0).hex()
   r,v=gamma.run(reg,'R24')
   assert v==g22 and r['cmd']==cmd
   m=np.array([int(i)for i in r['matriz'].split()]).reshape(3,3).T
  else:m,r=aplicar(k,cmd,y,q0)
  if caso=='transposta':m=m.T
  info[k]=(m.tolist(),r)
  return m
 ensaio.projetar_luz=luz
 try:t=cadeia(args,adaptar)
 finally:ensaio.projetar_luz=original
 t.update(caso=caso,gamas=tr)
 for m in t['modos']:
  if 'Q' in m:m['usada'],m['firmware']=info[m['k']]
 return t
if __name__=='__main__':
 with ProcessPoolExecutor(2) as pool,open('sensibilidade.jsonl','w') as f:
  for r in pool.map(ensaiar,['primeira22','fixa22','papel_icc','transposta']):
   print(json.dumps(r),file=f,flush=True)
   print(r['caso'],r['status'],flush=True)
