"""Independent sensor/geometry simulator; not original firmware and not hardware.
Physical calibration acceptance, DAC register limits and actual camera counts unknown."""
import sys,json,hashlib
from pathlib import Path
import numpy as np,fitz
from scipy.ndimage import shift
pdf,out=sys.argv[1:];p=fitz.open(pdf)[0];rng=np.random.default_rng(3185)
N=30000;n=np.arange(N);gain=(.72+.12*np.sin(2*np.pi*n/N))[:,None]*np.array([1,.94,.88]);offset=(.04+.015*np.cos(4*np.pi*n/N))[:,None]*np.array([1,1.2,.8])
# actual printed digital levels at interior, full field sampled at 200dpi.
def field(y):
 pix=p.get_pixmap(dpi=200,colorspace=fitz.csRGB,clip=fitz.Rect(77*72/25.4,(y-1)*72/25.4,989.8*72/25.4,(y+1)*72/25.4))
 ar=np.frombuffer(pix.samples,'u1').reshape(pix.height,pix.width,3)/255
 return dict(y=y,min=ar.min().item(),max=ar.max().item(),mean=ar.mean((0,1)).tolist())
bands=[field(y) for y in [250,340,399,420,441]];levels=[np.array(d['mean']) for d in bands];assert levels[0].min()==1 and levels[1].max()==0
# Input variables purposely injected to exercise failures. Calibration only in model.
res=[]
for case in ['nominal','offset_shift','gain_loss','dead_pixels','saturation','channel_skew','lamp_drift','reversed_levels']:
 g=gain.copy();b=offset.copy()
 if case=='offset_shift':b+=.12
 if case=='gain_loss':g*=.38
 if case=='dead_pixels':g[100:112]=0
 if case=='saturation':g*=1.7
 if case=='channel_skew':g[:,2]*=.4
 if case=='reversed_levels':g=-g;b+=.7
 def read(l,t=0):return np.clip(g*l+b+rng.normal(0,.0015,g.shape)+(0.04*t if case=='lamp_drift' else 0),0,1)
 w=np.mean([read(levels[0]) for i in range(16)],axis=0);k=np.mean([read(levels[1]) for i in range(16)],axis=0)
 span=w-k;valid=(span>.20)&(w<.985)&(k<.25)
 # hypothetical engineering thresholds for diagnostics; never OEM parameters.
 corrected=[];raw=[]
 for l in levels[2:]:
  a=read(l,1);raw.append(float(np.sqrt(np.mean((a-l)**2))))
  z=np.divide(a-k,span,out=np.full_like(a,np.nan),where=valid)
  corrected.append(float(np.sqrt(np.nanmean((z-l)**2))) if valid.any() else None)
 res.append(dict(case=case,valid_fraction=float(valid.mean()),bad_sensor_channels=int((~valid).sum()),saturated_white=int((w>=.985).sum()),mean_span=span.mean(0).tolist(),gray_rmse_before=raw,gray_rmse_after=corrected,guard=bool(valid.all() and all(v is not None and v<.02 for v in corrected))))
# registration marks in actual file: known ROI centroid of dark strokes, at 1200 DPI.
def center(x,y,axis):
 q=p.get_pixmap(dpi=1200,colorspace=fitz.csGRAY,clip=fitz.Rect((x-1)*72/25.4,(y-1)*72/25.4,(x+1)*72/25.4,(y+1)*72/25.4))
 a=255-np.frombuffer(q.samples,'u1').reshape(q.height,q.width).astype(float)
 line=a.sum(axis=0 if axis=='x' else 1); idx=np.arange(len(line))+(q.x if axis=='x' else q.y)+.5
 return float((idx@line)/line.sum()*25.4/1200)
x1,x2=[center(x,585.5,'x') for x in [76.2,990.6]]
y1,y2=[center(31.5,y,'y') for y in [55,155]]
geometry=dict(x_mm=x2-x1,y_mm=y2-y1,nominal_x=914.4,nominal_y=100,scale_x_error_pct=100*((x2-x1)/914.4-1),scale_y_error_pct=100*((y2-y1)/100-1))
# Hypothetical dual-camera overlap; periodic pattern can be ambiguous. Digital diagonal strip from actual R11.
q=p.get_pixmap(dpi=200,colorspace=fitz.csGRAY,clip=fitz.Rect(385*72/25.4,539*72/25.4,585*72/25.4,575*72/25.4))
img=np.frombuffer(q.samples,'u1').reshape(q.height,q.width).astype(float);roi=img[10:-10,100:-100];stitches=[]
for dx,dy in [(0,0),(3,2),(-6,-3),(20,0),(79,0)]:
 im=shift(img,(dy,dx),order=0,cval=255);score=[]
 for yy in range(-5,6):
  for xx in range(-95,96):
   b=im[10+yy:img.shape[0]-10+yy,100+xx:img.shape[1]-100+xx]
   score.append((float(np.mean((b-roi)**2)),xx,yy))
 score.sort();best=score[0];second=score[1]
 stitches.append(dict(injected_dx=dx,injected_dy=dy,best_dx=best[1],best_dy=best[2],best_mse=best[0],second_mse=second[0],ambiguous=bool(second[0]-best[0]<1e-6),matches=best[1:]==(dx,dy)))
r=dict(pdf_sha256=hashlib.sha256(Path(pdf).read_bytes()).hexdigest(),bands=bands,sensor=res,geometry=geometry,stitch_sim=stitches,limits='Engineering model thresholds only; no hardware, no firmware, no OEM stitch verification.')
Path(out).write_text(json.dumps(r,indent=2));print([(a['case'],a['guard']) for a in res],geometry,stitches)
