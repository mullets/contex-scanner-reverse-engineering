from original import focus,scope,verify,raw
from pathlib import Path
import fitz,numpy as np,hashlib,csv
from scipy.ndimage import gaussian_filter1d
files={'R01':'CAMP_HP815_Foco_R01.pdf','R03':'CAMP_HP815_Ajuste_Optico_R03.pdf','R20':'CAMP_HP815_4200_Contex_R20.pdf','R23':'CAMP_HP815_4200_Contex_R23.pdf','R24':'CAMP_HP815_4200_Contex_R24.pdf'}
import json
from functools import lru_cache
targets = [('R01',120),('R03',60)]+[(name,y) for name in ('R20','R23','R24') for y in (528,560)]
if not __debug__: raise RuntimeError('Executar sem -O')
for row in Path('hashes.txt').read_text().splitlines():
 h,n=row.split()
 assert hashlib.sha256(Path(n).read_bytes()).hexdigest()==h
@lru_cache(36)
def strip(name,y,blur,dpi):
 with fitz.open(files[name]) as d:
  p=d[0]
  clip=fitz.Rect(0,(y-.4)*72/25.4,p.rect.width,(y+.4)*72/25.4)
  z=p.get_pixmap(clip=clip,dpi=dpi,colorspace=fitz.csGRAY)
  row=np.frombuffer(z.samples,'u1').reshape(z.height,-1)[z.height//2]
  x=(np.arange(len(row))+.5)*25.4/dpi-p.rect.width*25.4/144
  g=gaussian_filter1d(row.astype(float),blur*dpi/25.4)/255
 return x,g
def signal(name,y,blur,zoom=1,dpi=1200,geo=None):
 out=[]
 for i,(k,b,l,h) in enumerate([(16.56730836,9579.22817,676,9714),(16.55610423,1102.26766,966,10004)]):
  dx,dy,tilt,z,sig=geo[i] if geo else (0,0,0,zoom if i else 1,blur)
  assert tilt==0 and z==(zoom if i else 1) and sig==blur
  x,g=strip(name,y+dy,blur,dpi)
  pos=(np.arange(10680)-b)/k
  if i and zoom!=1:
   mid=(.5*(965+10002)-b)/k
   pos=mid+(pos-mid)/zoom
  v=45+150*np.interp(pos+dx,x,g)
  v[:l]=0;v[h:]=0
  out.append(v)
 return np.concatenate(out).round().astype('u1')
def rows():
 for dpi in (600,1200,2400):
  for name,y in targets:
   for blur in (.12,.06,.05,.035,.025):
    yield 'independente',name,y,dpi,blur,1,True,signal(name,y,blur,1,dpi)
 for y in (60,180):
  yield 'auxiliar','R01',y,1200,.05,1,True,signal('R01',y,.05)
 for i,blur in enumerate([.12,.1,.085,.07,.06]+[.05]*10):
  yield 'foco_%02d'%i,'R01',120,1200,blur,1,i==0,signal('R01',120,blur)
 for i in range(7):
  zoom=1+i*.0001
  yield 'largura_%02d'%i,'R03',60,1200,.05,zoom,True,signal('R03',60,.05,zoom)
 for name in ['R20','R23','R24']:
  for zoom in (1,1.0006):
   yield 'faixa_IT8',name,100,1200,.05,zoom,True,signal(name,100,.05,zoom)
 for name,y in targets:
  if name=='R03': continue
  yield 'depois_B',name,y,1200,.05,1.0006,True,signal(name,y,.05,1.0006)
 for side,geo in json.loads(Path('geometrias.json').read_text()).items():
  for name,y in targets:
   yield 'fino_'+side,name,y,1200,.05,1.0006,True,signal(name,y,.05,1.0006,geo=geo)
 yield 'referencia','HP','','','',1,True,ref
 yield 'controle','uniforme','','','',1,True,np.full_like(ref,162)
 yield 'controle','nulo','','','',1,True,np.zeros_like(ref)
ref=np.fromfile('G6C2W42_OpticalAdjustpattern.CON','u1')[481:].reshape(-1,3)[:,1].copy()
def status(messages):
 d={k:[v,m] for k,v,m in messages}
 return [item for key in ['A','B','AB'] for item in d.get(key,['','sem_medida'])]
def compare(t):
 # Only supplementary optical measurements, averaged over the active interval.
 out=[]
 for i,j in [(676,9714),(11646,20684)]:
  u=ref[i:j].astype(float);v=t[i:j].astype(float)
  out.extend([np.corrcoef(u,v)[0,1] if np.std(v)>0 else '',np.sum(np.diff((v>110)*1)!=0)])
 return out
if __name__=='__main__':
 with open('teste09.csv','w') as f,open('teste10.csv','w') as g:
  w=csv.writer(f,lineterminator='\n');p=csv.writer(g,lineterminator='\n')
  head='serie perfil y_mm dpi sigma_mm ampliacao_B'.split()
  w.writerow(head+'retorno iniA fimA iniB fimB foco_A aval_A foco_B aval_B transicao aval_AB'.split())
  p.writerow(head+'ordenadas divergencias correlacao_A bordas_A correlacao_B bordas_B sha256_linha'.split())
  for *meta,init,t in rows():
   ret,edges,msg=focus(t,init)
   dif=scope(t)
   assert dif==0
   verify()
   w.writerow([*meta,ret,*edges,*status(msg)])
   p.writerow([*meta,len(t),dif,*compare(t),hashlib.sha256(t.tobytes()).hexdigest()])
