from banco import *
import gzip,base64
def matrix():
 for label,x,_,policy in [z for z in cases() if z[0] in ('R03_0.05_3_0','HP_3')]:
  for cam in (0,1):
   for present in (False,True):
    yield label+'_46_'+str(cam)+str(int(present)),x.copy(),policy,cam,present,True
  if policy=="model":
   from firmware import FW
   l,h,m,k=FW().bounds()[:4]
   x[:l]=0;x[h:10680+m]=0;x[10680+k:]=0
  for label2 in ['A','B','mesmo_B_em_A','A_escura_2','A_escura_1']:
   y=x.copy()
   if label2=='A':y[10680:]=0
   if label2=='B':y[:10680]=0
   if label2=='mesmo_B_em_A':y[:10680]=y[10680:];y[10680:]=0
   if label2.startswith('A_escura'):y[:10680]=int(label2[-1])
   yield label+'_'+label2,y,'replay',0,False,False
def execute(z):
 name,x,policy,cam,pres,select=z
 import hashlib
 inputs=[hashlib.sha256(t.tobytes()).hexdigest() for t in (x[:10680],x[10680:])]
 r=trial(x,cam=cam,select=select,policy=policy,reinsert=pres)
 a=r[0];a.pop('native')
 a.update(inputs=inputs,steps=r[3],pc=r[7],sha=r[13],logs=r[10],origin=r[2][1],gates=r[2][3],checks=r[12])
 print(name,r[3][-1],r[7],a['fin'],a['events'][-1],a['late'][:1],flush=True)
 return name,a
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:
  results=dict(pool.map(execute,matrix()))
 Path('zero27/ramos.json.gz.b64').write_bytes(base64.encodebytes(gzip.compress(json.dumps(results,default=int).encode(),mtime=0)))
