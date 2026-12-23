"""Geometry-only checks; no acceptance of OEM equivalence."""
import sys, csv, math, statistics
from pathlib import Path
import fitz
import numpy as np
root=Path(sys.argv[1]);out=Path(sys.argv[2]);mm=25.4/72
def measure(code):
 p=next(root.glob(code+'*.pdf'));return fitz.open(p)
def rects(page):
 return [(r['rect'].x0*mm,r['rect'].y0*mm,r['rect'].width*mm,r['rect'].height*mm) for r in page.get_drawings() if r.get('fill')==(0.,0.,0.) and r['rect'].width>0 and r['rect'].height>0]
f=measure('HAWK-F01'); rr=rects(f[0]);rows=[]
for w in [.1,.15,1/3,.4]:
 bars=[a for a in rr if abs(a[2]-w)<.002 and abs(a[3]-12)<.002]
 expected=int(914.4/(2*w)); assert len(bars)==expected
 xs=sorted(a[0] for a in bars)
 maxerr=max(abs((b-a)-2*w) for a,b in zip(xs,xs[1:]))
 assert maxerr<.003
 rows.append(dict(width_mm=w,count=len(bars),expected=expected,max_pitch_error_mm=maxerr,lp_per_mm=1/(2*w),nyquist_200dpi=200/50.8,below_nyquist=1/(2*w)<=200/50.8))
g=measure('HAWK-G01'); rr=rects(g[0]); st=[]
for x in [48.8,916.2]:
 a=sorted((z for z in rr if x-.01<=z[0]<x+16 and abs(z[2]-.5)<.002 and 1.49<=z[3]<3.76),key=lambda y:y[0])
 assert len(a)==16,(x,len(a)); hs=[z[3] for z in a]
 assert max(abs(abs(b-a)-.15) for a,b in zip(hs,hs[1:]))<.003
 st.append((x,len(a),max(hs)-min(hs)))
print('F01 bands:',rows,'G01 stairs:',st)
with (out/'focus_geometry.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
# exhaustive 1024 phases for ideal sampling; no actual scanner
with (out/'focus_phase_sweep.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['bar_mm','phase_cases','min_contrast_ideal','mean_contrast_ideal','max_contrast_ideal'])
 for bar in [.1,.15,1/3,.4]:
  pitch=.127
  center=(np.arange(512)[None,:]+np.arange(1024)[:,None]/1024)*pitch
  # exact integral of periodic black/white square wave for a pixel aperture
  def integral(t):
   n=np.floor(t/(2*bar));rem=t-n*2*bar;return n*bar+np.clip(rem-bar,0,bar)
  samp=(integral(center+pitch/2)-integral(center-pitch/2))/pitch
  contrast=np.quantile(samp,.95,axis=1)-np.quantile(samp,.05,axis=1)
  w.writerow([bar,len(contrast),float(contrast.min()),float(contrast.mean()),float(contrast.max())])
