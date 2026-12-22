from grade11 import *
from scipy.ndimage import affine_transform
import base64,gzip
refino="--refino" in sys.argv
def rec(side):
 name=('fino' if refino else 'releitura')+side+'_B'
 p=Path('../serie27')/(name+'.json')
 if p.is_file():return json.loads(p.read_text())['depois']
 return json.loads(gzip.decompress(base64.b64decode(Path('../serie27/evidencia.json.gz.b64').read_bytes())))[name]['depois']
def project(z,geom,d,x=0,y=0):
 h,w=z.shape
 v=np.empty_like(z)
 for j,(k,b,l,r) in enumerate([(16.56730836,9579.22817,676,9713),(16.55610423,1102.26766,965,10002)]):
  dx,dy,t,zoom,blur=geom[j]
  axis=((l+r)/2-b)/k
  a=w*j//2
  b0=(a+.5-w/2)*25.4/d-axis
  y0=(dy+t*b0/zoom/205)*d/25.4
  x0=(axis+b0/zoom+dx)*d/25.4+w/2-.5
  if j:
   y0-=y+t*x/205/zoom
   x0-=x/zoom
  v[:,a:a+w//2]=affine_transform(gaussian_filter(z.astype('f'),blur*d/25.4),[[1,t/205/zoom],[0,1/zoom]],offset=(y0,x0),output_shape=(h,w//2),order=1,mode='nearest').round().astype('u1')
 return v
def work(arg,delta=(0,0)):
 s,d=arg
 p,h=sheets['R20'];assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
 geom=rec(s)
 geom[1][0]+=delta[0];geom[1][1]+=delta[1]
 with fitz.open(p) as doc:original=pair(doc,d)
 z=[project(v,geom,d) for v in original]
 def render(second,x,y):
  if not (x or y):return z[second].copy()
  return project(original[second],geom,d,x,y)
 rows=[]
 for fb in ((3,) if refino else (0,2,3)):
  t,c,q,log=simulate(d,z,0,0,min(fb,2),4,render if fb==3 else None)
  pc,l,r,dy,av,ad,e,again=t[-1]
  good=pc=='0x1ace' and '0x765d' not in log and l>=2 and r>=2 and abs(dy)<=1 and abs(e)<=.75 and not again
  rows.append([s,d,fb,pc,l,r,dy,e,again,len(t),int(good),str(c),str(q)])
 return rows
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool,open('refino11.csv' if refino else 'continuar11.csv','w') as f:
  w=csv.writer(f);w.writerow('serie ppi modelo pc A B erroY residuo repetir tentativas criterio capturas comandos'.split())
  for rows in pool.map(work,[(s,d) for s in ('pp','pn','np','nn') for d in (200,300,400,421,600)]):
   w.writerows(rows);f.flush()
