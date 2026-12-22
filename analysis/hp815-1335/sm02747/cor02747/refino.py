from marcador import run
from entrada import *
from scipy.ndimage import affine_transform,gaussian_filter
from concurrent.futures import ProcessPoolExecutor
import csv,gzip,base64,json
ev=json.loads(gzip.decompress(base64.b64decode(Path('../serie27/evidencia.json.gz.b64').read_bytes())))
def batch(job):
 rev,side=job;pane(rev)
 x,y,t,z,sigma=ev['fino'+side+'_B']['depois'][1];assert abs(t)<1e-9
 axis=4200+((965+10002)/2-1102.26766)/16.55610423*200/25.4
 with fitz.open('../alvo/CAMP_HP815_4200_Contex_R%d.pdf'%rev) as d:
  p=d[0].get_pixmap(dpi=200,colorspace=fitz.csGRAY)
  assert p.width==8400
  a=np.frombuffer(p.samples,'u1').reshape(p.height,p.width)[:3210,6600:]
  v=gaussian_filter(a.astype('f'),sigma*200/25.4)
  v=affine_transform(v,[[1,0],[0,1/z]],offset=(y*200/25.4,(axis-6600-.5)*(1-1/z)+x*200/25.4),order=1,mode='constant',cval=255).round().astype('u1')
  v=np.pad(v,((0,0),(0,200)),constant_values=255)
 rows=[]
 for h in (1600,2600,3200):
  for dx in (-160,0,160):
   for caso in ('nominal','comprimido'):
    rows.append([side,h,dx,*run(rev,caso,v[:h,200+dx:1800+dx].copy())])
 return rows
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool,open('refino.csv','w') as f:
  w=csv.writer(f);w.writerow('serie linhas dx rev caso T versao ref Lw aw bw Lb ab bb ramo_440185'.split())
  for r in pool.map(batch,[(rev,s) for rev in (24,23) for s in ('pp','pn','np','nn')]):w.writerows(r);f.flush()
