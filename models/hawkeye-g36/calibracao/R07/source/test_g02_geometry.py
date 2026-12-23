"""Verify centers and counts in simulated reference payloads; only native line-center routine.
Native helper imported from existing R06 class (copy provided)."""
import sys,struct,math,csv,json
from pathlib import Path
import numpy as np,pefile
from unicorn import *
from unicorn.x86_const import *
from native_helper import Native
ROOT=Path(sys.argv[1]);OUT=Path(sys.argv[2])
import re
rr=[];stats=[]
for ver in ('793','796'):
 base=next(ROOT.glob('SCANtest'+ver+'-*'))/'inner';native=Native(base/'TargetDir/Cam_Ajst.dll',ver)
 for path in sorted((OUT/'LAB_NAO_INSTALAR').glob('LAB_G02_N*.con')):
  if 'NEG' in path.name:continue
  raw=path.read_bytes();ptr=int(re.search(rb'DataPointer=\s*(\d+)',raw).group(1));v=np.frombuffer(raw[ptr:],np.uint8).reshape(-1,3);n=len(v)
  pitch=.127 if n in (7200,7500) else 952.5/n;xx=500+(np.arange(n)+.5-n/2)*pitch
  for tag,lo,hi,expected in [('AL',24,60,13),('AR',940,976,13),('BL',61,79,8),('BR',921,939,8),('C1',155,285,195),('C2',435,565,162),('C3',715,845,130)]:
   q=np.where((xx>=lo)&(xx<=hi))[0];first,last=q[0],q[-1];z=v[:,1]<128
   ix=np.r_[0,np.flatnonzero(z[1:]!=z[:-1])+1,n]
   runs=[(int(l),int(r)) for l,r in zip(ix[:-1],ix[1:]) if z[l] and l>=first and r-1<=last]
   valid=[(l,r) for l,r in runs if l>0 and r<n and v[l-1,1]>128 and v[r,1]>128]
   stats.append(dict(version=ver,file=path.name,region=tag,expected_full_bars=expected,observed=len(runs),complete_native_testable=len(valid),pitch_mm=pitch,exact_full_count=len(runs)==expected))
   for l,r in valid:
    a=v[:,1];left=l-1+(int(a[l-1])-128)/(int(a[l-1])-int(a[l]));right=r-1+(128-int(a[r-1]))/(int(a[r])-int(a[r-1]));ref=(left+right)/2;wid=right-left
    ret,center,width=native.line(v,l-1,r,1);cx=500+(center+.5-n/2)*pitch
    expected_center=None
    if tag in ('BL','BR'):
     allc=[62+k+.25 for k in range(8,16)];allc=allc if tag=='BL' else [1000-x for x in allc]
     expected_center=min(allc,key=lambda x:abs(x-cx))
    rr.append(dict(version=ver,file=path.name,region=tag,actual=ret,center_mm=cx,oracle_center_px=ref,delta_px=abs(center-ref),width_delta_px=abs(width-wid),vector_center_mm=expected_center,vector_center_error_mm=abs(cx-expected_center) if expected_center is not None else None,match=ret==1 and abs(center-ref)<1e-6 and abs(width-wid)<1e-6))
for name,data in [('G02_native_centers',rr),('G02_counts',stats)]:
 with (OUT/'qa'/(name+'.csv')).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
print('native',len(rr),sum(x['match'] for x in rr),'counts',len(stats),sum(x['exact_full_count'] for x in stats),'B max geometric error mm',max(x['vector_center_error_mm'] for x in rr if x['vector_center_error_mm'] is not None))
