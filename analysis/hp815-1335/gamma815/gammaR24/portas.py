"""Chama o 1335 com os coeficientes da leitura, sem supor Q idêntico aos dados das portas."""
from acoplada import *
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'gammaFW'))
import gamma,struct,ensaio
from functools import lru_cache
@lru_cache(None)
def aplicar(k,cmd,y,q):
 reg=gamma.rows[k+1].copy()
 assert int(reg['modo'])==k and int(reg['ordem'])==k+2 and reg['gamma']=='1.0'
 assert struct.unpack('<6I',bytes.fromhex(reg['FA02']))==(cmd,cmd,cmd,0,0,0)
 reg['WB0107']=struct.pack('>9h',*q).hex()
 jan=bytearray.fromhex(reg['janela'])
 assert int.from_bytes(jan[18:22],'big')==1202+k
 jan[18:22]=y.to_bytes(4,'big')
 reg['janela']=jan.hex()
 r,v=gamma.run(reg,'R24')
 assert bytes(LUT)==v
 assert r['branco']==(214*cmd+127)//255
 return np.array([int(i)for i in r['matriz'].split()]).reshape(3,3).T,r
def completa(args):
 gr,g,delta,curva,canal,d,ini,pdf,branco,invertida=args
 assert branco=='FA02' and d==424
 registros={}
 def adaptar(k,cmd,y,q):
  m,r=aplicar(k,cmd,y,tuple(int(i) for i in q.ravel()))
  registros[k]=(m.tolist(),r)
  return m
 t=cadeia(args,adaptar)
 for m in t['modos']:
  if 'Q' in m:m['portas'],m['firmware']=registros[m['k']]
 return t
if __name__=='__main__':
 jobs=lote()
 jobs+=[grupos(424,curva=c,branco='FA02')[0] for c in ['direto','dupla','pot22','papel','menos10','mais10']]
 jobs+=[grupos(424,branco='FA02',invertida=True)[0],grupos(424,branco='FA02',ini=7)[0]]
 with ProcessPoolExecutor(4) as pool,open('portas.jsonl','w') as f:
  for r in pool.map(completa,jobs):
   print(json.dumps(r),file=f,flush=True)
   print(r['grupo'],r['status'],flush=True)
