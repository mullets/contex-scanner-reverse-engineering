from mtf_lab import *
from loader_lab import Loader
root=Path(sys.argv[1]);out=Path(sys.argv[2]);lab=out/'LAB_NAO_INSTALAR';p=lab/'LAB_G02_N7500.con';raw=p.read_bytes();ptr=int(re.search(rb'DataPointer=\s*(\d+)',raw).group(1));a=load(p);h=raw[:ptr].decode('ascii')
profiles=[]
for n in (3750,7500):
 b=a if n==3750 else np.stack([np.interp(np.linspace(0,7499,15000),np.arange(7500),a[:,i]) for i in range(3)],axis=1).round().astype(np.uint8)
 d={'ScannerName':'CAMP LAB C2 HYPOTHESIS','CameraCount':'2','Width':str(6*n),'CameraAPix':str(3*n),'CameraBPix':str(3*n),'CenterLines':f'{n} 0 0','SCANtst6.exe Build':'LAB_R08'}
 q='\n'.join(k+'='+d.get(k,v) if '=' in t else t for t in h.splitlines() for k,v in [t.split('=',1) if '=' in t else (t,'')])+'\n'
 q=re.sub(r'DataPointer=.*',f'DataPointer={0:10d}',q);q=re.sub(r'DataPointer=.*',f'DataPointer={len(q.encode()):10d}',q)
 f=lab/f'LAB_G02_C2_{n}x2.con';f.write_bytes(q.encode()+b.tobytes());profiles.append(f)
rows=[]
for ver in ('793','796'):
 native=Loader(next(root.glob('SCANtest'+ver+'-*'))/'inner/TargetDir/Cam_Ajst.dll',ver)
 for f in profiles:
  for ref in ['G6C2W36_OpticalAdjustmentPattern.con','G6_H_C2W42_OpticalAdjustpattern.CON']:
   r=native.run(f.read_bytes(),ref);rows.append(dict(version=ver,input=f.name,ref=ref,**r));print(ver,f.name,ref,r.get('display_rgb_exact'),r.get('camera_offsets'),flush=True)
(out/'qa'/'dual_loader.json').write_text(json.dumps(rows,indent=2))
