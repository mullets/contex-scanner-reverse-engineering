"""Engineering simulation of stage sequence, NOT OEM calibration code or firmware.
Reference and acquisition from actual R10 PDF / native IT8 extraction; no writes."""
import sys,json,hashlib
from pathlib import Path
import fitz,numpy as np
from it8_native import window,run
from scipy.ndimage import gaussian_filter
exe,pdf,ref,out=sys.argv[1:5]
p=fitz.open(pdf)[0]
dpi=100
def get(rect):
 q=p.get_pixmap(dpi=dpi,colorspace=fitz.csRGB,clip=fitz.Rect(*[x*72/25.4 for x in rect]))
 return np.frombuffer(q.samples,'u1').reshape(q.height,q.width,3).astype(float)/255
# Simulated per-pixel nonuniform gain, bias and channel mixing.
rng=np.random.default_rng(3185)
x=np.linspace(0,1,get((76.2,195,990.6,295)).shape[1])
gain=(.72+.1*np.sin(2*np.pi*x))[:,None]*np.array([1,.94,.87])
bias=(.035+.015*np.cos(4*np.pi*x))[:,None]*np.array([1,1.3,.7])
def measure(rgb):
 return np.clip(rgb*gain+bias+rng.normal(0,.002,rgb.shape),0,1)
white=get((76.2,195,990.6,295));black=get((76.2,315,990.6,375))
w,b=measure(white).mean(0),measure(black).mean(0)
assert white.min()==white.max()==1 and black.min()==black.max()==0
gray=[]
for y in [390,411,432]:
 a=get((76.2,y+2,990.6,y+16));v=measure(a)
 norm=(v-b)/(w-b)
 gray.append(dict(level=float(a.mean()),before_rmse=float(np.sqrt(np.mean((v-a)**2))),after_rmse=float(np.sqrt(np.mean((norm-a)**2))),channel_mean=norm.mean((0,1)).tolist()))
# Native acquisition with 3185 raw dimensions: X=.67 in, Y=1 in, 8 x 7 in.
a=window(pdf,203.2,200,.67*25.4,25.4)
observ=run(exe,a,200);assert observ['ok']
rgb=np.array(observ['patches'])/255
# Check native values against digitally rendered centers independently (not known ROI fed to SM).
sx,sy=93,55;scale=186/196.6
centers=[(sx+(95.42+(1.5+c)*7.5-87.12)*scale,sy+(61.5+(1.5+r)*7.5*.88-57.98)) for r in range(12) for c in range(22)]
centers += [(sx+(95.42+(4.46 if c==0 else (c+.5)*7.5 if c<23 else 175.0)-87.12)*scale,sy+(61.5+111.9*.88-57.98)) for c in range(24)]
r=p.get_pixmap(dpi=200,colorspace=fitz.csRGB)
im=np.frombuffer(r.samples,'u1').reshape(r.height,r.width,3)
expected=np.array([im[round(y*200/25.4),round(x*200/25.4)] for x,y in centers])/255
error=np.abs(rgb-expected)*255
mirror=run(exe,a[:,::-1].copy(),200);mrgb=np.array(mirror['patches'])/255
# Orientation guard is an engineering check, not claimed OEM: descending grayscale.
def order(z):return float(np.corrcoef(np.arange(24),z[-24:].mean(1))[0,1])
# Simulated color matrix recovering DIGITAL PDF values, train/test holdout.
mix=np.array([[.91,.04,.02],[.03,.88,.05],[.04,.02,.86]])
raw=rgb@mix+np.array([.018,.032,.023]);raw+=rng.normal(0,.0015,raw.shape)
X=np.c_[raw,np.ones(len(raw))];test=np.arange(288)%5==0
M=np.linalg.lstsq(X[~test],rgb[~test],rcond=None)[0]
pred=np.clip(X[test]@M,0,1)
rmse=lambda u,v:float(np.sqrt(np.mean((u-v)**2))*255)
# D50 reference gamut check from existing R09 audit; digital colors are not physical reference.
lab=[]
for line in open(ref):
 v=line.split()
 if len(v)==9:
  try:lab.append([float(t) for t in v[4:7]])
  except ValueError:pass
assert len(lab)==288
result=dict(status='simulation, not OEM or physical calibration',pdf_sha256=hashlib.sha256(Path(pdf).read_bytes()).hexdigest(),
 basic=dict(white_flat=True,black_flat=True,simulated_gain_min=float((w-b).min()),simulated_gain_max=float((w-b).max()),gray=gray),
 it8_native=dict(success=observ['ok'],count=len(rgb),max_center_error_8bit=float(error.max()),mean_center_error_8bit=float(error.mean()),within_1=int(np.sum(np.max(error,1)<=1.000001)),normal_gray_order=order(rgb),mirror_localized=mirror['ok'],mirror_gray_order=order(mrgb),original_window_in=[.67,1,8,7]),
 color_matrix_simulated=dict(train_count=int((~test).sum()),holdout_count=int(test.sum()),before_rmse_8bit=rmse(raw[test],rgb[test]),after_rmse_8bit=rmse(pred,rgb[test]),matrix=M.tolist(),reference_count=len(lab),reference_certified=False),
 write_parameters='blocked; no device',stitch='not executed: hardware configuration/eligibility unconfirmed',ntsc_srgb_verification='digital holdout only; OEM profile verification not executed')
Path(out).write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
