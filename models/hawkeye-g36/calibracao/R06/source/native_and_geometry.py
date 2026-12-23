"""Offline only. Usage: python native_and_geometry.py EXTRACTED_ROOT. Requires fitz, numpy, pefile, unicorn.
No scanner calls, no patched binaries, no synthetic CON file output."""
from pathlib import Path
import sys,struct,re,csv,json,hashlib,collections,math
import numpy as np,fitz,pefile
from unicorn import *
from unicorn.x86_const import *
ROOT=Path(sys.argv[1]); HERE=Path(__file__).resolve().parents[1]; QA=HERE/'qa'; F=HERE/'folhas'; QA.mkdir(exist_ok=True)
M=72/25.4
pdfs={p.name[5:8]:p for p in F.glob('*.pdf')}
docs={k:fitz.open(p) for k,p in pdfs.items()}
def raster(k,x0,y0,x1,y1,dpi,color=False):
 p=docs[k][0]; pix=p.get_pixmap(matrix=fitz.Matrix(dpi/72,dpi/72),clip=fitz.Rect(x0*M,y0*M,x1*M,y1*M),colorspace=fitz.csRGB if color else fitz.csGRAY,alpha=False)
 a=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,pix.n)
 return a[a.shape[0]//2].copy()
def write(name,rows):
 with (QA/(name+'.csv')).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for i in rows for k in i)));w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class Native:
 def __init__(self,dll,ver):
  p=pefile.PE(str(dll)); self.im=p.get_memory_mapped_image();self.u=u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(0x10000000,(len(self.im)+4095)&~4095);u.mem_write(0x10000000,self.im)
  u.mem_map(0x20000000,0x200000);u.mem_map(0x30000000,0x1000)
  self.obj=0x20001000;self.data=0x20010000;self.out=0x20002000;self.esp=0x201f0000;self.end=0x30000000;self.center=0x10021320+(0x90 if ver=='793' else 0);self.split_start=0x10015d05-(0x10 if ver=='793' else 0);self.split_end=0x10015d45-(0x10 if ver=='793' else 0)
  self.stub=0x30000100;u.mem_write(0x1003f3dc,struct.pack('<I',self.stub));u.hook_add(UC_HOOK_CODE,self.find,begin=self.stub,end=self.stub)
  self.ctx=u.context_save()
 def find(self,u,addr,size,user):
  sp=u.reg_read(UC_X86_REG_ESP);ret,addr,start=struct.unpack('<3I',u.mem_read(sp,12));needle=bytes(u.mem_read(addr,64)).split(b'\0')[0]
  u.reg_write(UC_X86_REG_EAX,self.txt.find(needle,start)&0xffffffff);u.reg_write(UC_X86_REG_ESP,sp+12);u.reg_write(UC_X86_REG_EIP,ret)
 def header(self,raw):
  u=self.u;u.context_restore(self.ctx);self.txt=raw[:100].split(b'\0')[0];u.mem_write(self.esp,struct.pack('<I',self.end));u.reg_write(UC_X86_REG_ESP,self.esp);u.reg_write(UC_X86_REG_ECX,self.obj);u.emu_start(0x10006120,self.end,count=500)
  return u.reg_read(UC_X86_REG_EAX)&255
 def rgb(self,raw):
  if len(raw)%3:raise ValueError('only valid triples for this test')
  u=self.u;u.context_restore(self.ctx);a=[0x20080000,0x200c0000,0x20100000];n=len(raw)//3
  u.mem_write(self.data,raw);u.mem_write(self.obj+0x31c,struct.pack('<3I',*a));u.reg_write(UC_X86_REG_EBP,self.data);u.reg_write(UC_X86_REG_ESI,self.obj);u.reg_write(UC_X86_REG_EDI,len(raw));u.reg_write(UC_X86_REG_ESP,self.esp)
  u.emu_start(self.split_start,self.split_end,count=20*len(raw)+100);assert u.reg_read(UC_X86_REG_EIP)==self.split_end
  return all(bytes(u.mem_read(addr,n))==raw[i::3] for i,addr in enumerate(a))
 def line(self,a,start,stop,channel=0):
  a=np.ascontiguousarray(a,np.uint8); n=len(a);channels=1 if a.ndim==1 else a.shape[1];u=self.u;u.context_restore(self.ctx)
  u.mem_write(self.obj,b'\0'*0x100);u.mem_write(self.data,a.tobytes());u.mem_write(self.obj+0x10,struct.pack('<I',self.data));u.mem_write(self.obj+0x38,struct.pack('<I',n));u.mem_write(self.obj+0x4c,struct.pack('<I',1 if channels==1 else 2));u.mem_write(self.out,b'\0'*8)
  u.mem_write(self.esp,struct.pack('<9I',self.end,0,start,stop,128,self.out,channel,0,0));u.reg_write(UC_X86_REG_ESP,self.esp);u.reg_write(UC_X86_REG_ECX,self.obj)
  u.emu_start(self.center,self.end,count=300*n+1000);assert u.reg_read(UC_X86_REG_EIP)==self.end
  return u.reg_read(UC_X86_REG_EAX)&255,struct.unpack('<d',u.mem_read(self.out,8))[0],struct.unpack('<d',u.mem_read(self.obj,8))[0]
# Geometry: direct vector extraction (units independent of generation source)
geo=[]
for k,p in sorted(pdfs.items()):
 pg=docs[k][0]; dr=pg.get_drawings(); dims=[pg.rect.width/M,pg.rect.height/M]
 expected={'G01':(1000,150),'F01':(1020,160),'C01':(1066.8,220),'P01':(210,297)}[k]
 assert len(docs[k])==1 and max(abs(a-b) for a,b in zip(dims,expected))<.002 and not pg.get_images()
 assert all(pg.rect.contains(x['rect']) for x in dr)
 assert all(pg.rect.contains(fitz.Rect(s['bbox'])) for b in pg.get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans'])
 result=dict(file=p.name,sha256=sha(p),width_mm=dims[0],height_mm=dims[1],vectors=len(dr),ok=True)
 if k=='G01':
  rec=[(x['rect'].x0/M,150-x['rect'].y1/M,x['rect'].width/M,x['rect'].height/M) for x in dr if x.get('fill')==(0.,0.,0.)]
  for y,w in [(99,.5),(87,.9144),(75,1.0)]:
   a=sorted(t for t in rec if abs(t[1]-y)<.003 and abs(t[2]-w)<.003 and abs(t[3]-7)<.003 and (t[0]<70 or t[0]>930));assert len(a)==26
   for subset,edge in [(a[:13],42.8),(a[13:],957.2)]:
    assert subset[0][0]<edge<subset[-1][0]+subset[-1][2]
    assert abs(subset[6][0]+subset[6][2]/2-edge)<.002
    assert max(abs(b[0]-a[0]-2*w) for a,b in zip(subset,subset[1:]))<.002
   assert max(abs(a[i][0]+a[-i-1][0]+w-1000) for i in range(13))<.002
  s=sorted(t for t in rec if abs(t[1]-43)<.003 and abs(t[2]-.5)<.003);assert len(s)==32
  for i in range(16):
   assert abs(s[i][3]-(1.5+.15*i))<.002 and abs(s[i][3]-s[-i-1][3])<.002 and abs(s[i][0]+s[-i-1][0]+.5-1000)<.002
  for x in (135,865):
   for y in (25,125):
    assert any(abs(d['rect'].x0/M-(x-2))<.002 and abs(d['rect'].width/M-4)<.002 and abs(150-d['rect'].y0/M-y)<.002 for d in dr)
  assert any(abs(d['rect'].width/M-914.4)<.002 and d['rect'].height<.1 for d in dr)
  result.update(edge_bands=6,edge_bars=78,stairs=32,xy100=True)
 geo.append(result)
write('pdf_geometry',geo)
# Profile source rows from actual PDF raster, 30mm crops; Y is PDF top-origin
regions={
 'G01':[(f'A_{y}_{side}',x-16,150-y-4,x+16,150-y-3) for y in (99,87,75) for side,x in [('L',42.8),('R',957.2)]]+
       [(f'B_{h:.3f}_{side}',x-2,150-43-h-.015,x+19,150-43-h+.015) for h in (1.425,1.575,2.025,2.625,3.225,3.675,3.825) for side,x in [('L',50.8),('R',933.7)]]+
       [(f'C_{y}',210,150-y-4,240,150-y-3) for y in (94,80,66)],
 'F01':[(f'F{i}',100,y+3,130,y+4) for i,y in enumerate((48,70,92,114))],
 'P01':[(f'P{i}',25,y+3,55,y+4) for i,y in enumerate((44,64,84,104,124,144,164))],
 'C01':[(f'T{i}',300,220-y-9,330,220-y-8) for i,y in enumerate((156,132,108,84,60))]
}
rows=[];rgb=[];headers=[];cnt=[];samples=[];analog=[]
for ver in ('793','796'):
 base=next(ROOT.glob('SCANtest'+ver+'-*'))/'inner'; dll=base/'TargetDir/Cam_Ajst.dll'; nat=Native(dll,ver)
 for ref in base.rglob('*'):
  if ref.suffix.lower()!='.con':continue
  raw=ref.read_bytes(); h=nat.header(raw);ptr=int(re.search(rb'DataPointer=\s*(\d+)',raw).group(1));payload=raw[ptr:];ok=nat.rgb(payload)
  headers.append(dict(version=ver,file=ref.name,expected=1,actual=h,match=h==1));rgb.append(dict(version=ver,file=ref.name,region='OEM reference',dpi='',pixels=len(payload)//3,match=ok))
 for k,p in pdfs.items():
  h=nat.header(p.read_bytes());headers.append(dict(version=ver,file=p.name,expected=0,actual=h,match=h==0))
  for label,x0,y0,x1,y1 in regions[k]:
   for dpi in (200,600,1200,2400):
    a=raster(k,x0,y0,x1,y1,dpi,True);raw=a.tobytes();ok=nat.rgb(raw);rgb.append(dict(version=ver,file=p.name,region=label,dpi=dpi,pixels=len(a),match=ok))
    # Actual grayscale samples and deterministic variations; oracle interpolates 128-crossings independently.
    for variation in ('raw','blur','noise','low_contrast'):
     v=a[:,1].astype(float)
     if variation=='blur':v=np.convolve(np.pad(v,1,mode='edge'),[.2,.6,.2],mode='valid')
     if variation=='noise':v+=np.random.default_rng(47).normal(0,8,len(v))
     if variation=='low_contrast':v=80+(v/255)*96
     v=np.clip(np.rint(v),0,255).astype(np.uint8)
     z=v<128;ii=np.r_[0,np.flatnonzero(z[1:]!=z[:-1])+1,len(z)]
     candidates=[(int(l),int(r)) for l,r in zip(ii[:-1],ii[1:]) if z[l] and l>0 and r<len(v) and v[l-1]>128 and v[r]>128]
     if not candidates:continue
     l,r=candidates[len(candidates)//2];lf=l-1+(int(v[l-1])-128)/(int(v[l-1])-int(v[l]));rf=r-1+(128-int(v[r-1]))/(int(v[r])-int(v[r-1]));refc=(lf+rf)/2;refw=rf-lf
     ret,center,width=nat.line(v,l-1,r);ce=abs(center-refc);we=abs(width-refw)
     analog.append(dict(version=ver,file=p.name,region=label,dpi=dpi,variation=variation,expected_center=refc,actual_center=center,center_error_px=ce,width_error_px=we,match=ret==1 and ce<1e-6 and we<1e-6))
    # Thresholded profile; find isolated complete dark runs and exercise original center routine.
    # Guard ends of runs; no window ending on dark run is offered to the native function.
    b=np.where(a[:,1]<128,0,255).astype(np.uint8);ix=np.r_[0,np.flatnonzero(b[1:]!=b[:-1])+1,len(b)]
    pairs=[(int(l),int(r)) for l,r in zip(ix[:-1],ix[1:]) if b[l]==0 and l>0 and r<len(b)]
    if k=='G01' and label.startswith('B_'):
     cnt.append(dict(version=ver,region=label,dpi=dpi,count=len(pairs)))
    if not pairs:
     r,c,w=nat.line(b,0,len(b)-1);rows.append(dict(version=ver,file=p.name,region=label,dpi=dpi,expected_found=0,actual=r,center_error_px='',width_error_px='',match=r==0));continue
    # first, middle, last complete bar and channel variants (gray + RGB G)
    for l,r in sorted(set([pairs[0],pairs[len(pairs)//2],pairs[-1]])):
     expected_center=(l+r-1)/2;expected_width=r-l+1/255
     for channels in (1,3):
      z=b if channels==1 else np.stack((np.full_like(b,255),b,np.full_like(b,255)),axis=1)
      ret,center,width=nat.line(z,l-1,r,0 if channels==1 else 1);ce=abs(center-expected_center);we=abs(width-expected_width)
      rows.append(dict(version=ver,file=p.name,region=label,dpi=dpi,channels=channels,expected_found=1,actual=ret,center_error_px=ce,width_error_px=we,match=ret==1 and ce<1e-6 and we<1e-6))
 for raw,expected,label in [(b'[Oscilloscope]\n',1,'marker only'),(b'%PDF-1.7',0,'PDF magic'),(b'not a header [Oscilloscope]',1,'marker anywhere')]:
  h=nat.header(raw);headers.append(dict(version=ver,file=label,expected=expected,actual=h,match=h==expected))
write('native_analog',analog);write('native_header',headers);write('native_rgb',rgb);write('native_line_centers',rows);write('staircase_counts',cnt)
for n,a in [('header',headers),('rgb',rgb),('line centers',rows),('analog',analog)]:
 print(n,len(a),'match',sum(r['match'] for r in a)); print('failures', [r for r in a if not r['match']][:6])
expected_counts={1.425:16,1.575:15,2.025:12,2.625:8,3.225:4,3.675:1,3.825:0}
assert all(c['count']==expected_counts[float(c['region'].split('_')[1])] for c in cnt)
assert all(r['match'] for a in (headers,rgb,rows,analog) for r in a)
print('stairs',len(cnt),'geometry',len(geo))
