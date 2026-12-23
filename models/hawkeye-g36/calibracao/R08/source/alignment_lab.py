from mtf_lab import *
from native_helper import Native
import fitz
root=Path(sys.argv[1]);out=Path(sys.argv[2]);pdf=Path(sys.argv[3]);a=load(Path(sys.argv[4]))
pg=fitz.open(pdf)[0];m=72/25.4;dpi=2400;res=dpi/25.4
p=pg.get_pixmap(matrix=fitz.Matrix(dpi/72,dpi/72),clip=fitz.Rect(20*m,72*m,980*m,78*m),colorspace=fitz.csGRAY,alpha=False)
img=np.frombuffer(p.samples,np.uint8).reshape(p.height,p.width)
lo=np.min(a,axis=0);hi=np.max(a,axis=0)
n=7500;xx=500+(np.arange(n)+.5-n/2)*.127
def raster(dx,scale,dy,tilt):
 xs=500+(xx-500)*scale+dx
 ys=75+dy+(xs-500)*tilt/1000
 sub=xs[:,None]+(np.arange(16)+.5-8)*.127*scale/16
 ix=np.floor(sub*res-p.x).astype(int).clip(0,p.width-1);iy=np.floor(ys*res-p.y).astype(int).clip(0,p.height-1)
 v=img[iy[:,None],ix].mean(axis=1)/255
 return np.round(lo+v[:,None]*(hi-lo)).astype(np.uint8)
def centers(v,native,lo,hi):
 z=v[:,1]<128;ix=np.r_[0,np.flatnonzero(z[1:]!=z[:-1])+1,n]
 out=[]
 for l,r in zip(ix[:-1],ix[1:]):
  if z[l] and l>0 and r<n and xx[l]>=lo and xx[r-1]<=hi:
   ret,c,w=native.line(v,int(l-1),int(r),1)
   if ret!=1:continue
   out.append(500+(c+.5-n/2)*.127)
 return out
rows=[]
for ver in ['793','796']:
 native=Native(next(root.glob('SCANtest'+ver+'-*'))/'inner/TargetDir/Cam_Ajst.dll',ver)
 for name,dx,scale,dy,tilt in [('nominal',0,1,0,0),('vertical_+0.15mm',0,1,.15,0),('vertical_-0.15mm',0,1,-.15,0),('tilt_0.35mm_per_m',0,1,0,.35),('horizontal_+0.5mm',.5,1,0,0),('scale_+0.2pct',0,1.002,0,0)]:
  v=raster(dx,scale,dy,tilt)
  L=centers(v,native,24,60);R=centers(v,native,940,976);BL=centers(v,native,61,79);BR=centers(v,native,921,939)
  l=min(L,key=lambda x:abs(x-42.8));r=min(R,key=lambda x:abs(x-957.2));w=r-l;ctr=(r+l)/2
  row=dict(version=ver,case=name,dx_mm=dx,scale=scale,dy_mm=dy,tilt_mm_per_m=tilt,A_left=len(L),A_right=len(R),B_left=len(BL),B_right=len(BR),width_mm=w,center_x_mm=ctr,vertical_pass=len(BL)==len(BR)==8,width_dev_pct=(w/914.4-1)*100,lab_width_pass=abs(w/914.4-1)<=.001)
  print(row,flush=True);rows.append(row)
with (out/'qa'/'alignment_native_centers.csv').open('w') as f:
 wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
