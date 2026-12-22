"""Lê, regula e relê os dois canais sem repor a geometria ao trocar de câmera."""
from serie import *
import os,sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'serie9'))
cwd=Path.cwd()
os.chdir(here.parent/'serie9')
from medir import focus,scope,verify,status
os.chdir(cwd)
def line(pair,sheet=pdf):
 out=[]
 for i,(dx,dy,t,z,b) in enumerate(pair):
  out.append(optics(i,dx,dy,t,z,sheet=sheet,linked=b)[i*10680:i*10680+10680])
 return np.concatenate(out)
def measure(pair,init=True):
 ret=[]
 for name in [Path("CAMP_HP815_Foco_R01.pdf"),pdf]:
  t=line(pair,name)[:,0].copy()
  t[:676]=0;t[9714:11646]=0;t[20684:]=0
  if name!=pdf:ret.extend(status(focus(t,init)[2]))
  else:ret.append(scope(t))
  os.chdir(here.parent/'serie9')
  try:verify()
  finally:os.chdir(cwd)
 return ret
class Par(Bancada):
 def __init__(self,pair,cam,adj):
  super().__init__(cam,adj)
  self.pair=pair
  self.x,self.y,self.t,self.z,self.b=pair[cam]
  self.linked=True
 def capture(self):
  self.record()
  return line(self.pair)
 def record(self):
  self.pair[self.cam]=[self.x,self.y,self.t,self.z,self.b]
  self.moves.append(self.pair[self.cam].copy())
 def focus(self):
  self.record()
  return line(self.pair,Path("CAMP_HP815_Foco_R01.pdf"))
def main(s):
 side={'pp':(1,1),'pn':(1,-1),'np':(-1,1),'nn':(-1,-1)}[s]
 pair=[[d*.30,d*.50,d*.60,1,.12] for d in side]
 rows=[]
 # Mesmo perfil de foco nas duas câmeras. Só prossegue após OK nos três canais.
 for j,b in enumerate([.12,.1,.085,.07,.06]+[.05]*16):
  for a in pair:a[4]=b
  vals=measure(pair,j==0)
  rows.append([s,'foco',j,b,*vals])
  if vals[1:6:2]==['OK']*3:break
 assert vals[1:6:2]==['OK']*3
 for adj in (True,False):
  for cam in (0,1):
   name=('par' if adj else 'releitura')+s
   start=[v.copy() for v in pair]
   bench=Par(pair,cam,adj)
   rgb=bench.capture();g=bench.focus()
   p={14:np.full_like(rgb,195),40:np.full_like(rgb,195),15:g,42:g,43:g,44:g,45:g}
   r=registrar(name,cam,rgb,bench,adj,p,False)
   r['antes']=start;r['depois']=pair
   (here/(name+'_'+'AB'[cam]+'.json')).write_text(json.dumps(r,default=int,separators=(',',':')))
   rows.append([s,name,'AB'[cam],pair[cam][4],*measure(pair)])
 with (here/('par_'+s+'.csv')).open('w') as f:
  w=csv.writer(f);w.writerow('serie etapa leitura_ou_camera sigma focoA A focoB B transicao AB divergencias10'.split())
  w.writerows(rows)
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:list(pool.map(main,['pp','pn','np','nn']))
