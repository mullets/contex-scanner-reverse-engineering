from original import focus,scope,verify,raw
from pathlib import Path
import fitz,numpy as np,hashlib,csv
from scipy.ndimage import gaussian_filter1d
files={'R01':'CAMP_HP815_Foco_R01.pdf','R03':'CAMP_HP815_Ajuste_Optico_R03.pdf','R24':'CAMP_HP815_4200_Contex_R24.pdf'}
import json
from functools import lru_cache
targets = [('R01',120),('R03',60)]+[('R24',528),('R24',560)]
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
def signal(name,y,blur,zoom=1,dpi=1200,geo=None,stress='nominal'):
 out=[]
 for i,(k,b,l,h) in enumerate([(16.56730836,9579.22817,676,9714),(16.55610423,1102.26766,966,10004)]):
  dx,dy,tilt,z,sig=geo[i] if geo else (0,0,0,zoom if i else 1,blur)
  assert tilt==0 and z==(zoom if i else 1) and (not geo or sig==.05)
  x,g=strip(name,y+dy,blur,dpi)
  if stress=='emenda':
   _,soft=strip(name,y+dy,.120,dpi)
   g=g+(soft-g)*np.clip((18-abs(x))/5,0,1)
  if stress=='B' and i:
   x,g=strip(name,y+dy,.065,dpi)
  pos=(np.arange(10680)-b)/k
  if i and zoom!=1:
   mid=(.5*(965+10002)-b)/k
   pos=mid+(pos-mid)/zoom
  lo,hi=(60,180) if stress=='impressao' else (45,195)
  v=lo+(hi-lo)*np.interp(pos+dx,x,g)
  v[:l]=0;v[h:]=0
  out.append(v)
 return np.concatenate(out).round().astype('u1')
def rows():
 cases={'nominal':(1200,.05),'desfoque':(1200,.06),'B':(1200,.05),'impressao':(600,np.hypot(.05,.025)),'emenda':(1200,.05)}
 for side,geo in {'base':None,**json.loads(Path('geometrias.json').read_text())}.items():
  for name,y in targets:
   for stress,(dpi,blur) in cases.items():
    zoom=1 if geo is None else 1.0006
    yield side,stress,name,y,dpi,blur,zoom,True,signal(name,y,blur,zoom,dpi,geo,stress)
 yield 'controle','uniforme','uniforme','','','',1,True,np.full_like(ref,162)
 yield 'controle','nulo','nulo','','','',1,True,np.zeros_like(ref)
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
  head='serie cenario perfil y_mm dpi sigma_mm ampliacao_B'.split()
  w.writerow(head+'retorno iniA fimA iniB fimB foco_A aval_A foco_B aval_B transicao aval_AB'.split())
  p.writerow(head+'ordenadas divergencias correlacao_A bordas_A correlacao_B bordas_B sha256_linha'.split())
  for *meta,init,t in rows():
   ret,edges,msg=focus(t,init)
   dif=scope(t)
   assert dif==0
   verify()
   w.writerow([*meta,ret,*edges,*status(msg)])
   p.writerow([*meta,len(t),dif,*compare(t),hashlib.sha256(t.tobytes()).hexdigest()])
