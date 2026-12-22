from run import *
from folhas import foco
from functools import lru_cache
dpi=1200
r20=Path('CAMP_HP815_4200_Contex_R20.pdf')
assert hashlib.sha256(r20.read_bytes()).hexdigest()=='35b27be2ea3787b577a17cee67ea45b697afbe5aa1463509888b54c740c439b0'
@lru_cache(60)
def strip(sheet,dy,blur):
 with fitz.open(sheet) as d:
  p=d[0];y=p.rect.height/2+dy*72/25.4
  z=p.get_pixmap(dpi=dpi,colorspace=fitz.csGRAY,clip=fitz.Rect(0,y-.4,p.rect.width,y+.4))
  row=np.frombuffer(z.samples,'u1').reshape(z.height,-1)[z.height//2]
  x=(np.arange(len(row))+.5)*25.4/dpi-(550 if sheet==pdf else 533.4)
  return x,gaussian_filter1d(row.astype(float),blur*dpi/25.4)/255
def optics(cam,dx=0,dy=0,tilt=0,zoom=1,blur=.05,sheet=pdf,scale=1,linked=None):
 out=[]
 for i,(k,b,l,h) in enumerate([(16.56730836,9579.22817,676,9713),(16.55610423,1102.26766,965,10002)]):
  x=(np.arange(10680)-b)/k
  axis=((l+h)/2-b)/k
  local=(x-axis)/(zoom if i==cam else 1)
  a=(axis+local+(dx if i==cam else 0))/scale
  y=(dy+tilt*local/205 if i==cam else np.zeros_like(local))
  g=np.zeros_like(local)
  bins=np.rint(y*20).astype(int)
  for j in np.unique(bins):
   mask=bins==j
   g[mask]=np.interp(a[mask],*strip(sheet,j/20,linked if i==cam and linked is not None else blur))
  out.append(45+150*g)
 return np.repeat(np.concatenate(out).round().astype('u1')[:,None],3,axis=1)
if __name__=='__main__':
 assert np.array_equal(optics(0),render(1))
 for cam in (0,1):
  for dx,dy,tilt in [(0,0,0),(.5,0,0),(0,.5,0),(0,0,.5),(0,1,0),(0,0,1),(.35,.65,.5)]:
   r=trial(optics(cam,dx,dy,tilt),short=True)
   i=6+cam*10
   print(cam,dx,dy,tilt,np.round(r[0][-1][i:i+4],4),flush=True)
