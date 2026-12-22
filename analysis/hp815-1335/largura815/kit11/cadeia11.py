"""Estado de saída do teste 27 na aquisição de emenda 02885, sem novo ajuste mecânico."""
import sys,csv,hashlib,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import fitz
sys.dont_write_bytecode=True
import numpy as np
from scipy.ndimage import affine_transform, gaussian_filter
from stitch import pair,simulate
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from opcao import ROOT,L,PDF as pdf,OUT
sys.path.insert(0,str(ROOT/'diag11'))
from janelas import Janela, classe_sm
saida=OUT/'kit11'
saida.mkdir(exist_ok=True)
sha=hashlib.sha256(pdf.read_bytes()).hexdigest()
assert sha=={42:'7e354c5a083eefe49140a3592721c7f89015b4b2be09ba483a15b602de9b154d',40:'d9b5b8085b1d825b9ee18ef2f29c0e79b60133bdc1e76444c956706181a6c422'}[L]
nome='direto100' if '--direto100' in sys.argv else ''
entrada=json.loads(Path('../comum/kit27/'+(nome or 'direto050')+'.json').read_text())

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
