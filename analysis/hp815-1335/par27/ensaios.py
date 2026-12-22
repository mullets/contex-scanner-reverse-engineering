from run import *
from versao import digest,exehash
import csv,gzip,base64,json
def cases():
 for cam in (0,1):
  for name in ('R03','HP','HPmix','f.044','f.050','f.060'):
   yield cam,name,None
  if edition=='02746':
   for level in [0,1,2]:yield cam,'R03',level
  else:
   for name in ('s1.0006','s1.0007','s1.0008','auto'):yield cam,name,None
def simulate(params):
 cam,name,level=params
 k=edition+'_'+name+'_'+'AB'[cam]+('' if level is None else '_escura'+str(level))
 r=run(cam,name,level,level is None,False)
 info=r[0]
 assert r[13]==digest
 logs=[x for x in r[10] if x[0] in ['focus','focus_next','verdict','target','click','ajuste','metrics','repeat','botao','select','83_04']]
 print(k,r[3][-1],r[7],[(x[2],x[3]) for x in logs if x[0]=='verdict'],[x[12+cam] for x in info['branch'] if x[4]=='0x1000f744'][:2],flush=True)
 item={l:info[l] for l in ['branch','signals','marks','turns','late','fin','events','images','sensorlog','bounds','ini','passes','wire','transport']}
 item.update(sha=digest,exe=exehash,cam=cam,mode=name,level=level,origin=r[2][1],steps=r[3],pc=r[7],logs=logs,checks=r[12])
 return k,item
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:
  d=dict(pool.map(simulate,cases()))
 Path(__file__).with_name(edition+'.json.gz.b64').write_bytes(base64.encodebytes(gzip.compress(json.dumps(d,default=int,separators=(',',':')).encode(),mtime=0)))
