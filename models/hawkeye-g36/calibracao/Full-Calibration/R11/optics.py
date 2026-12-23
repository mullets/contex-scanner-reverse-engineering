"""Native Test 9 and registration checks: R10 versus dedicated R08 reference.
The R10 ruler is not an OEM focus or stitch target."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,fitz
from scipy.ndimage import gaussian_filter1d
from mtf_lab import MTF,load
from native_helper import Native
dll,pdf,refpath,out=sys.argv[1:];assert hashlib.sha256(Path(dll).read_bytes()).hexdigest()=='e54ac7e2a7a2ea210ed997ef9e95662716408eb4d70dc6c19f93928751ef4744'
ref=load(Path(refpath));n=len(ref);mtf=MTF(dll,'793');native=Native(dll,'793')
# Match 7500 numeric samples for R08 wrapper, across 914.4 mm R10 field.
p=fitz.open(pdf)[0];x=76.2+(np.arange(n)+.5)*914.4/n
def profile(y):
 q=p.get_pixmap(dpi=1200,colorspace=fitz.csRGB,clip=fitz.Rect(74*72/25.4,(y-.05)*72/25.4,993*72/25.4,(y+.05)*72/25.4))
 a=np.frombuffer(q.samples,'u1').reshape(q.height,q.width,3).mean(axis=0)
 return np.rint(a[np.clip(np.rint(x*1200/25.4-q.x).astype(int),0,q.width-1)]).astype('u1')
tests=[]
for name,a in [('R08_G02_control',ref),('R10_white',profile(250)),('R10_black',profile(340)),('R10_gray',profile(420)),('R10_ruler_525mm',profile(525)),('R10_diagonal_544mm',profile(544)),('R10_chevron_557mm',profile(557)),('R10_chevron_567mm',profile(567))]:
 for cfg,counts,limit in [('one',[n],20),('two_hypothetical',[n//2,n-n//2],25)]:
  _,d=mtf.go(a,ref,counts=counts,limit=limit);tests.append(dict(case=name,cameras=cfg,**d));print(name,cfg,d['accepted'],d['min_rgb'],d['max_dev'],flush=True)
# Native line-center subroutine: digital ruler registration centers using narrow ROIs.
# At y=587 the crosses have horizontal bars: use y=585.5 for vertical centers.
g=profile(585.5)[:,0];# active extremes may lie exactly at border; separately sample both beyond field.
q=p.get_pixmap(dpi=1200,colorspace=fitz.csGRAY,clip=fitz.Rect(70*72/25.4,585.45*72/25.4,997*72/25.4,585.55*72/25.4))
a=np.frombuffer(q.samples,'u1').reshape(q.height,q.width).mean(0)
# Resample to 1200 dpi array within emulator size limits (43796 samples).
a=np.rint(a).astype('u1');centers=[]
for mm in [76.2,990.6]:
 c=mm*1200/25.4-q.x;lo=int(c-35);hi=int(c+35);ret,center,aux=native.line(a,lo,hi);centers.append(dict(nominal_mm=mm,ret=ret,center_sample=center,aux=aux,estimated_mm=(center+q.x)*25.4/1200))
r=dict(mtf=tests,centers=centers,measured_width_mm=centers[1]['estimated_mm']-centers[0]['estimated_mm'],warning='R10 is not an OEM optical adjustment chart; comparison is diagnostic only')
Path(out).write_text(json.dumps(r,indent=2));print(centers,r['measured_width_mm'])
