"""R10 print tolerances using original marker/IT8 routines. Digital scan only."""
import sys,json
from pathlib import Path
import numpy as np
from scipy.ndimage import affine_transform,shift,gaussian_filter
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'R10'))
from marker_native import run as marker,window as marker_window
from it8_native import run as it8,window as it8_window
exe,pdf,out=sys.argv[1:4]
m=marker_window(pdf,1600);c=it8_window(pdf,203.2,200,.67*25.4,25.4)
def distort(a,sx,sy,dx,dy):
 h,w=a.shape[:2];mat=np.diag([1/sy,1/sx]);offset=np.array([h/2,w/2])-mat@np.array([h/2+dy,w/2+dx])
 if a.ndim==3:mat=np.diag([1/sy,1/sx,1]);offset=np.r_[offset,0]
 return affine_transform(a,mat,offset,order=1,cval=255,prefilter=False)
cases=[('normal',1,1,0,0,0,255),('scale_x_minus_0.1%',.999,1,0,0,0,255),('scale_x_plus_0.1%',1.001,1,0,0,0,255),('scale_y_minus_0.1%',1,.999,0,0,0,255),('scale_y_plus_0.1%',1,1.001,0,0,0,255),('scale_xy_minus_1%',.99,.99,0,0,0,255),('scale_xy_plus_1%',1.01,1.01,0,0,0,255),('feed_plus_10mm',1,1,0,79,0,255),('feed_minus_10mm',1,1,0,-79,0,255),('feed_plus_25mm',1,1,0,197,0,255),('lateral_plus_5mm',1,1,39,0,0,255),('lateral_minus_5mm',1,1,-39,0,0,255),('lateral_plus_10mm',1,1,79,0,0,255),('lateral_minus_10mm',1,1,-79,0,0,255),('contrast_20_235',1,1,0,0,20,235),('contrast_40_220',1,1,0,0,40,220),('contrast_50_205',1,1,0,0,50,205),('contrast_60_192',1,1,0,0,60,192),('contrast_70_180',1,1,0,0,70,180),('blank',1,1,0,0,255,255),('inverted',1,1,0,0,255,0)]
def apply(a,z):
 _,sx,sy,dx,dy,lo,hi=z
 return np.rint(lo+distort(a,sx,sy,dx,dy).astype(float)*(hi-lo)/255).astype('u1')
res=[]
for z in cases:
 mm,cc=apply(m,z),apply(c,z);a=marker(exe,mm);b=it8(exe,cc,200);p=np.array(b['patches'])
 corr=float(np.corrcoef(np.arange(24),p[-24:].mean(1))[0,1]) if b['ok'] and p[-24:].mean(1).std()>0 else None
 res.append(dict(case=z[0],scale_x=z[1],scale_y=z[2],dx_px=z[3],dy_px=z[4],black=z[5],white=z[6],marker=a['identified'],marker_pc=a['pc'],it8=b['ok'],gray_correlation=corr,orientation_guard=corr is not None and corr<-.8,marker_fault=a['fault'],it8_fault=b['fault']))
 Path(out).write_text(json.dumps(res,indent=2));print(res[-1],flush=True)
