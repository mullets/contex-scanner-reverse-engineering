"""Native color target finder; synthetic scans, no actual device."""
import sys,json
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter,rotate
from it8_native import run,window
exe,r09,r10,out=sys.argv[1:5]
results=[]
for rev,pdf in [('R09',r09),('R10',r10)]:
 for width,x,y,dpi,gamma,case in [(254,0,0,200,.4545,'wide'),(203.2,0,0,200,.4545,'edge'),(203.2,15.24,25.4,200,.4545,'prior_sm_window'),(203.2,.67*25.4,25.4,200,.4545,'native_raw_window'),(203.2,15.24,25.4,200,1,'linear'),(203.2,15.24,25.4,100,.4545,'100dpi'),(203.2,15.24,25.4,300,.4545,'300dpi'),(203.2,15.24,25.4,200,.625,'gamma1.6'),(203.2,15.24,25.4,200,.4545,'blur'),(203.2,15.24,25.4,200,.4545,'noise'),(203.2,15.24,25.4,200,.4545,'tilt'),(203.2,15.24,25.4,200,.4545,'blank'),(203.2,15.24,25.4,200,.4545,'mirror')]:
  a=window(pdf,width,dpi,x,y)
  a=np.round(255*(a.astype(float)/255)**gamma).astype('u1')
  if case=='blur':a=gaussian_filter(a,(1.5,1.5,0))
  if case=='noise':a=np.clip(a.astype(float)+np.random.default_rng(3185).normal(0,4,a.shape),0,255).astype('u1')
  if case=='tilt':a=rotate(a,.4,reshape=False,order=1,cval=255)
  if case=='blank':a[:]=255
  if case=='mirror':a=a[:,::-1].copy()
  z=run(exe,a,dpi);z.update(rev=rev,width_mm=width,xoff_mm=x,yoff_mm=y,dpi=dpi,gamma=gamma,case=case,expected=case not in ('blank','mirror'))
  results.append(z);Path(out).write_text(json.dumps(results,indent=2));print(rev,case,z['ok'],z['nonzero'],z['fault'],flush=True)
