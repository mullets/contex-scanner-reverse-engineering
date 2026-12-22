"""Estado de saída do teste 27 na aquisição de emenda 02885, sem novo ajuste mecânico."""
import sys,csv,hashlib,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import fitz
sys.dont_write_bytecode=True
import numpy as np
from scipy.ndimage import affine_transform, gaussian_filter
from stitch import pair,simulate
pdf=Path('../kit/815-03-R24.pdf')
assert hashlib.sha256(pdf.read_bytes()).hexdigest()=='7e354c5a083eefe49140a3592721c7f89015b4b2be09ba483a15b602de9b154d'
nome='direto100' if '--direto100' in sys.argv else ''
entrada=json.loads(Path('../kit27/'+(nome or 'direto050')+'.json').read_text())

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
