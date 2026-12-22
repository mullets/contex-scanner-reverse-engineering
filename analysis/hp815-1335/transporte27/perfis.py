

import fitz, numpy as np, csv,sys
from scipy.ndimage import gaussian_filter1d
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
pdf=Path('CAMP_HP815_Ajuste_Optico_R03.pdf')
def raster(dpi,blur,field,scale=1,dy=0,mask=False):
 with fitz.open(pdf) as d:
  p=d[0];y=(60-dy)*72/25.4
  z=p.get_pixmap(dpi=dpi,colorspace=fitz.csGRAY,clip=fitz.Rect(0,y-.4,p.rect.width,y+.4))
  row=np.frombuffer(z.samples,'u1').reshape(z.height,-1)[z.height//2]
  x=(np.arange(len(row))+.5)*25.4/dpi-550
  g=gaussian_filter1d(row.astype(float),blur*dpi/25.4)/255
 out=[]
 for i,(k,b,l,h) in enumerate([(16.56730836,9579.22817,676,9713),(16.55610423,1102.26766,965,10002)]):
  if field=='ideal':
   k=(h-l)/545.45;b=l+(8 if i else 537.45)*k
  v=45+150*np.interp((np.arange(10680)-b)/(k*scale),x,g)

  if mask:v[:l]=0;v[h+1:]=0
  out.append(v)
 return np.repeat(np.concatenate(out).round().astype('u1')[:,None],3,axis=1)

import re,hashlib
assert hashlib.sha256(pdf.read_bytes()).hexdigest()=="0d46d354f050f8475ec1d3fabe2166937d50f000f84e04525ff8a30b46faa44c"
a=np.fromfile("G6C2W42_OpticalAdjustpattern.CON","u1")[481:]
def unpack(file):
 b=Path(file).read_bytes()
 assert hashlib.md5(b).hexdigest() in ['5e9607ce8672234bb3700639f94c8fef','8fb560ba731547678f54d5500992a521']
 n=int(re.search(rb'DataPointer= *(\d+)',b)[1])
 for name,sz in re.findall(rb'([\w.]+)= *(\d+)',b[:n])[1:]:
  d=b[n:n+int(sz)];n+=int(sz)
  if name.startswith(b'Oscil'):
   p=int(re.search(rb'DataPointer= *(\d+)',d)[1]);h=d[:p]
   assert b'FirmwareBuild=1335' in h and b'Firmware Revision=77' in h
   yield name.decode(),np.frombuffer(d[p:],'u1').reshape(2,10680,-1)
 assert n==len(b)
