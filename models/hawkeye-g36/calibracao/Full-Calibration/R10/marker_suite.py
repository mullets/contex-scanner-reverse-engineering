"""Native marker suite, synthetic acquisition; no ROI position given to OEM."""
import sys,json
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter,rotate,shift
from marker_native import run,window
exe,pdf,out=sys.argv[1:4]
results=[]
for h in [1600,2600,3200]:
 for dx in [-80,0,80]:
  base=window(pdf,h,dx)
  for case in ['normal','blur','noise','tilt','contrast','blank','mirror']:
   if h!=1600 and case not in ('normal','blur','blank'):continue
   if dx!=0 and case in ('contrast','blank','mirror'):continue
   a=base.copy()
   if case=='blur':a=gaussian_filter(a,1.5)
   if case=='noise':a=np.clip(a.astype(float)+np.random.default_rng(3185).normal(0,9,a.shape),0,255).astype('u1')
   if case=='tilt':a=rotate(a,.4,reshape=False,order=1,cval=255)
   if case=='contrast':a=(60+.52*a).astype('u1')
   if case=='blank':a[:]=255
   if case=='mirror':a=a[:,::-1].copy()
   r=run(exe,a);r.update(height=h,dx=dx,case=case,expected=case not in ('blank','mirror'))
   results.append(r);Path(out).write_text(json.dumps(results,indent=2))
   print(h,dx,case,r['identified'],r['pc'],r['fault'],flush=True)
