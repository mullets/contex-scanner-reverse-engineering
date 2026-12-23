"""Reconstruct experimental oscilloscope profiles. No file is named as OEM; no scanner I/O.
Usage: python build_profiles.py EXTRACTED_ROOT OUT [TEST_CORPUS]
"""
from pathlib import Path
import fitz,numpy as np,re,sys,json,hashlib,csv
ROOT=Path(sys.argv[1]);OUT=Path(sys.argv[2]);TEST=Path(sys.argv[3]) if len(sys.argv)>3 else OUT/'QA_PROFILES';TEST.mkdir(parents=True,exist_ok=True)
LAB=OUT/'LAB_NAO_INSTALAR';LAB.mkdir(exist_ok=True);F=OUT/'folhas';M=72/25.4
original=next((ROOT/'SCANtest796-44461').rglob('G6C1W25_OpticalAdjustpattern.CON'));b=original.read_bytes()
ptr=int(re.search(rb'DataPointer=\s*(\d+)',b).group(1));template=b[:ptr].decode('ascii');source=np.frombuffer(b[ptr:],np.uint8).reshape(-1,3)
lo=np.percentile(source,1,axis=0);hi=np.percentile(source,99,axis=0)
def header(n):
 d={'ScannerName':'CAMP LAB HC68A','Firmware Revision':'0','Firmware Build':'0','SCANtst6.exe Revision':'0','SCANtst6.exe Build':'LAB_R07','Date':'23/12/2026','Time':'00.00.00','Width':str(n*3),'CameraCount':'1','ScannerWidth(1/1200)':'43200','Generation':'6','CameraAPix':str(n*3),'CameraBPix':'0','CameraCPix':'0','CameraDPix':'0','CenterLines':f'{n//2} 0 0'}
 s='\n'.join((k+'='+d.get(k,v)) if '=' in line else line for line in template.splitlines() for k,v in [line.split('=',1) if '=' in line else (line,'')])+'\n'
 s=re.sub(r'DataPointer=.*',f'DataPointer={0:10d}',s);s=re.sub(r'DataPointer=.*',f'DataPointer={len(s.encode()):10d}',s)
 return s.encode('ascii')
rows=[]
def write(name,arr,folder,origin,y=None,mode=''):
 n=len(arr);raw=header(n)+np.ascontiguousarray(arr,np.uint8).tobytes();p=folder/(name+'.con');p.write_bytes(raw)
 assert int(re.search(rb'DataPointer=\s*(\d+)',raw).group(1))+3*n==len(raw)
 rows.append(dict(file=p.name,source=origin,scan_y_top_mm=y,pixels=n,bytes=len(raw),mode=mode,sha256=hashlib.sha256(raw).hexdigest()))
def raster(p,y,n,pitch=.127,polarity=1):
 doc=fitz.open(p);pg=doc[0];w=pg.rect.width/M
 # high-resolution horizontal slice. For P01, place center of A4 in hypothetical white full span.
 span=n*pitch; x0=(w-span)/2;x1=x0+span
 dpi=2400;res=dpi/25.4
 rect=fitz.Rect(max(0,x0)*M,(y-.015)*M,min(w,x1)*M,(y+.015)*M)
 pix=pg.get_pixmap(matrix=fitz.Matrix(dpi/72,dpi/72),clip=rect,colorspace=fitz.csGRAY,alpha=False)
 v=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width)[pix.height//2]/255.
 xp=(np.arange(pix.width)+pix.x+.5)/res
 pts=x0+(np.arange(n)[:,None]+(np.arange(16)+.5)/16)*pitch
 vals=np.interp(pts,xp,v,left=1,right=1).mean(axis=1)
 if polarity==-1:vals=1-vals
 return np.round(lo[None,:]+vals[:,None]*(hi-lo)[None,:]).clip(0,255).astype(np.uint8)
pdfs={p.name[5:8]:p for p in F.glob('*.pdf')}
for n in (7200,7500,10680):
 # keep 914.4 mm active span for alternative 10680 counts, extrapolated pitch.
 pitch=.127 if n in (7200,7500) else 952.5/n
 arr=raster(pdfs['G02'],75,n,pitch)
 write(f'LAB_G02_N{n}',arr,LAB,'G02 integrated',75,f'PDF; pitch {pitch:.8f} mm; OEM 25-inch channel quantiles')
# alternative geometry/polarity, purely exploratory
write('LAB_G02_N7500_NEG',raster(pdfs['G02'],75,7500,polarity=-1),LAB,'G02 integrated',75,'inverted luminance hypothesis')
xp=np.linspace(0,1,len(source));xx=np.linspace(0,1,7500);a=np.stack([np.interp(xx,xp,source[:,i]) for i in range(3)],axis=1).round().astype(np.uint8)
write('LAB_G6C1W25_RESAMPLED_N7500',a,LAB,original.name,None,'normalized x; original signal from a different scanner; comparison only')
for k,ys in {'G01':[47.5,59.5,71.5,104.375,52.5,66.5,80.5],'F01':[54,76,98,120],'P01':[49,69,89,109,129,149,169],'C01':[55.5,79.5,103.5,127.5,151.5]}.items():
 for i,y in enumerate(ys):
  write(f'QA_{k}_Y{i+1}_N7500',raster(pdfs[k],y,7500),TEST,pdfs[k].name,y,'padded A4; not full-field' if k=='P01' else 'PDF raster diagnostic row; not OEM')
with (OUT/'qa'/'candidate_profiles.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(OUT/'qa'/'source_model.json').write_text(json.dumps({'name':original.name,'sha256':hashlib.sha256(b).hexdigest(),'DataPointer':ptr,'pixel_triples':len(source),'RGB_1_percentile':lo.tolist(),'RGB_99_percentile':hi.tolist(),'hypotheses':[7200,7500,10680]},indent=2))
print('profiles',len(rows))
