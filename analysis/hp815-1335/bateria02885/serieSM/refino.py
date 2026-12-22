"""Lê a região do marcador de B na geometria final, antes da compensação digital do teste 11."""
import base64,gzip,json
from teste import *
from scipy.ndimage import affine_transform
e=Path('../serie27/evidencia.json.gz.b64')
ev=json.loads(gzip.decompress(base64.b64decode(e.read_bytes())))
src=Path('../CAMP_HP815_4200_Contex_R20.pdf')
assert hashlib.sha256(src.read_bytes()).hexdigest()=='35b27be2ea3787b577a17cee67ea45b697afbe5aa1463509888b54c740c439b0'
with fitz.open(src) as d:
 p=d[0].get_pixmap(dpi=200,colorspace=fitz.csGRAY)
 A=np.frombuffer(p.samples,'u1').reshape(p.height,p.width)
 start=(p.width-8400)//2
 A=A[:3200,start:start+8400]
with open('refinoSM.csv','w') as f:
 wcsv=csv.writer(f)
 wcsv.writerow('pdf caso dx altura classe versao it8 Lw aw bw Lb ab bb extrator assistente f0 f1 f2 f3'.split())
 for side in ('pp','pn','np','nn'):
  x,y,t,z,sigma=ev['fino'+side+'_B']['depois'][1]
  assert abs(t)<1e-9
  axis=4200+((965+10002)/2-1102.26766)/16.55610423*200/25.4
  g=gaussian_filter(A.astype('f'),sigma*200/25.4)
  V=affine_transform(g,[[1,0],[0,1/z]],offset=(y*200/25.4,(axis-.5)*(1-1/z)+x*200/25.4),order=1,mode='constant',cval=255).round().astype('u1')
  for h in (1600,2600,3200):
   for off in (-160,0,160):wcsv.writerow(run('R20',side,off,V[:h]))
  f.flush()
