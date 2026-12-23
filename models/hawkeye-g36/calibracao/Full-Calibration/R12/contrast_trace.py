"""Controlled comparison: R11 vs black-only candidate vs R12 same code.
Native x86 finder and decoder; measurement in 200-dpi digital raster, not a physical scan."""
import sys,json,tempfile
from pathlib import Path
from marker_trace import *
from build import build
exe,r11,r12,hp,marker,out=sys.argv[1:]
with tempfile.TemporaryDirectory() as tmp:
 candidate=Path(tmp)/'candidate.pdf';build(Path(hp),Path(marker),candidate,merge_bars=False)
 r=[]
 for rev,pdf in [('R11',r11),('black_only',candidate),('R12',r12)]:
  a=window(pdf);rmin=int(a[512:535,900:1300].min());seam=int(a[523,900]);profile=a[510:537,900].tolist()
  for lo,hi in [(0,255),(40,220),(50,205),(60,192),(70,180)]:
   b=np.rint(lo+a.astype(float)*(hi-lo)/255).astype('u1');d=run(exe,b)
   r.append(dict(rev=rev,lo=lo,hi=hi,raster_min=rmin,seam_dn=seam,profile=profile,**d))
   print(rev,lo,hi,d['identified'],seam,flush=True)
 Path(out).write_text(json.dumps(r,indent=2))
