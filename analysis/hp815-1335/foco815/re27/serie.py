import sys
from pathlib import Path
sys.path.insert(1,str(Path(__file__).resolve().parent.parent/'serie27'))
from optica import *
import json,base64,gzip
from versao import digest,exehash
class Bancada:
 def __init__(self,cam,adjust=True,dx=.30,dy=.50,t=.60,scale=1):
  self.cam=cam;self.adjust=adjust;self.scale=scale
  self.x=dx;self.y=dy;self.t=t;self.z=1;self.b=.12
  self.moves=[];self.linked=False
 def capture(self):
  self.moves.append([self.x,self.y,self.t,self.z,self.b])
  return optics(self.cam,self.x,self.y,self.t,self.z,scale=self.scale,linked=self.b if self.linked else None)
 def turn(self):
  self.b=max(.05,round(self.b-.01,2))
  self.moves.append([self.x,self.y,self.t,self.z,self.b])
  return self.focus()
 def focus(self):
  if self.linked:return optics(self.cam,self.x,self.y,self.t,self.z,sheet=Path("CAMP_HP815_Foco_R01.pdf"),linked=self.b)
  return foco(self.b)
 def zoom(self,z):
  self.z=z
  return self.capture()
 def fine(self,vals,flags,limits):
  a,b,l,r=vals
  if self.adjust:
   if not flags[1]:self.x+=np.sign(a-b)*.05
   if not flags[2] or not flags[3]:
    if abs(l-r)>85:self.t-=np.sign(r-l)*.12
    if abs((l+r)/2-800)>60:self.y-=np.sign((l+r)/2-800)*.10
  return self.capture()
def execute(cam,name,verbose=False):
 opt=dict(acoplado=(True,.3,.5,.6),reverso=(True,-.3,-.5,-.6),fixo=(False,0,0,0),controle=(False,.3,.5,.6),nominal=(True,0,0,0),mecanica=(True,.30,.50,.60),inverso=(True,-.30,-.50,-.60),vertical=(True,0,0,.75),centro=(True,.3,0,0),menor=(True,0,0,0,.999),maior=(True,0,0,0,1.001))
 extra={f'{side}{n:03d}':(True,d*.3,d*.5,d*.6) for side,d in [('pos',1),('neg',-1)] for n in (50,60,70,80,90,100,110)}
 opt.update(extra)
 bench=Bancada(cam,*opt.get(name,opt['nominal']))
 alturas={'preto':340,'regua':508,'diag':528,'malha':560}
 assert name in opt or name in ('HP','R01','branco') or (name[:3] in ('R20','R23','R24') and name[3:] in alturas)
 bench.linked=name in extra or name in ('acoplado','reverso')
 if name in extra:bench.b=int(name[-3:])/1000
 adj=bench.adjust and name in opt
 if not adj:bench.b=.05
 rgb=bench.capture()
 if name=='branco':rgb[:]=195
 if name[:3] in ('R20','R23','R24'):
  sheet=r20 if name.startswith('R20') else Path('alvo')/f'CAMP_HP815_4200_Contex_{name[:3]}.pdf'
  if name[:3]=='R23':assert hashlib.sha256(sheet.read_bytes()).hexdigest()=='a548a0ea17c3bf39b8475c43bd713e56cb5805920b0f4c545f21d4c55dbf3234'
  if name[:3]=='R24':assert hashlib.sha256(sheet.read_bytes()).hexdigest()=='aac64ad8245aef630ee2dbbcbf2d4db0b5b9c59af5634afeaf98647dbec6ba23'
  offset=alturas[name[3:]]-300
  rgb=optics(0,dy=offset,sheet=sheet)
  rgb[10680:]=optics(1,dy=offset,sheet=sheet)[10680:]
 if name=='HP':
  assert hashlib.sha256(Path('G6C2W42_OpticalAdjustpattern.CON').read_bytes()).hexdigest()=='aecb550bb1a0b2732168bbd38e8b3ff25b414bb19e14eb234a81df97e8646cf4'
  rgb=a.reshape(-1,3).copy()
 if name=='R01':rgb=foco(.05)
 g=bench.focus()
 patterns={40:np.full_like(rgb,195),14:np.full_like(rgb,195),15:g,42:g,43:g,44:g,45:g}
 return registrar(name,cam,rgb,bench,adj,patterns,verbose,policy="replay" if name=="HP" else "model")
def registrar(name,cam,rgb,bench,adj,patterns,verbose,policy="model"):
 r=trial(rgb,policy=policy,cam=cam,select=True,plate_delay=2,patterns=patterns,bench=bench if adj else None,feedback=bench.zoom if adj else None,verbose=verbose)
 assert r[13]==digest
 logs=[v for v in r[10] if v[0] in ('target','focus_next','focus','fine','coarse','verdict','ajuste','metrics','click','repeat','select')]
 out={k:r[0][k] for k in ('signals','events','fin','branch','late','sensorlog')}
 out.update(cam=cam,name=name,moves=bench.moves,logs=logs,steps=r[3],pc=r[7],origin=r[2][1],sha=digest,exe=exehash,checks=r[12])
 print(name,cam,r[3],r[7],[v[3] for v in logs if v[0]=='verdict'],flush=True)
 return out
if __name__=='__main__':
 import sys
 r=execute(int(sys.argv[1]),sys.argv[2],len(sys.argv)>3)
 for x in r['logs']:
  if x[0] in ('fine','coarse','target','metrics','verdict','focus_next'):print(x)
 print(r['moves'][-3:])
