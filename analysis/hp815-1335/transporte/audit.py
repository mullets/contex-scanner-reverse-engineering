from original import trial,sha,raw
from raw import a
import fitz, numpy as np, csv,sys
from scipy.ndimage import gaussian_filter1d
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
pdf=Path('CAMP_HP815_Ajuste_Optico_R03.pdf')
def raster(dpi,blur,field,scale=1,dy=0):
 with fitz.open(pdf) as d:
  p=d[0];y=(60-dy)*72/25.4
  z=p.get_pixmap(dpi=dpi,colorspace=fitz.csGRAY,clip=fitz.Rect(0,y-.4,p.rect.width,y+.4))
  row=np.frombuffer(z.samples,'u1').reshape(z.height,-1)[z.height//2]
  x=(np.arange(len(row))+.5)*25.4/dpi-550
  g=gaussian_filter1d(row.astype(float),blur*dpi/25.4)/255
 out=[]
 for i,(k,b,l,h) in enumerate([(16.56730836,9579.22817,676,9713),(16.55610423,1102.26766,965,10002)]):
  if field=='ideal':
   k=(h-l)/545.45;b=l+(8 if i else 537.45)*k
  v=45+150*np.interp((np.arange(10680)-b)/(k*scale),x,g)
  v[:l]=0;v[h+1:]=0
  out.append(v)
 return np.repeat(np.concatenate(out).round().astype('u1')[:,None],3,axis=1)
def cases():
 for mode in ['ideal','con']:
  for dpi in [600,1200,2400]:
   for blur in [.035,.06,.09]:
    for cam in [0,1]:
     yield ('R03',mode,dpi,blur,1,0,421,cam,1,'direct')
  for route in ['wrapper','pre','second']:
   for cam in [0,1]:yield ('R03',mode,1200,.06,1,0,421,cam,1,route)
  for scale,dy,ppi in [(.999,0,421),(1.001,0,421),(1,-1.4,421),(1,1.4,421),(1,0,400),(1,0,420),(1,0,422)]:
   for cam in [0,1]:yield ('R03',mode,1200,.06,scale,dy,ppi,cam,1,'direct')
 for route in ['direct','wrapper','pre','second']:
  for cam in [0,1]:
   for ch in [0,1,2]:yield ('HP','CON',0,0,1,0,421,cam,ch,route)
 for c in ['zero','uniforme','rampa','ruido']:yield(c,'controle',0,0,1,0,421,0,1,'direct')
def test(t):
 n,m,d,b,s,y,p,c,ch,r=t
 if n=='HP':line=a.reshape(-1,3)
 elif n=='R03':line=raster(d,b,m,s,y)
 elif n=='zero':line=np.zeros((21360,3))
 elif n=='uniforme':line=np.full((21360,3),128)
 elif n=='rampa':line=np.arange(64080).reshape(-1,3)%250
 else:line=np.random.default_rng(27).integers(2,251,(21360,3))
 return [*t,*trial(line,p,c,ch,r)]
if __name__=='__main__':
 print('SHA256 DLL',sha(raw),'R03',sha(pdf.read_bytes()))
 with open('bateria.csv','w',newline='') as f,ProcessPoolExecutor(max_workers=3) as pool:
  w=csv.writer(f);w.writerow('fonte campo dpi sigma escala dy ppi camera canal rota EAX hostA hostB estadoA estadoB padrao inicioA ativoA inicioB ativoB comparacao erro continua sha256_text'.split())
  for res in pool.map(test,cases()):w.writerow(res);f.flush()
