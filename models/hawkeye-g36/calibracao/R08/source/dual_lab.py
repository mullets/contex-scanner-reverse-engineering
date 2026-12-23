from mtf_lab import *
root=Path(sys.argv[1]);out=Path(sys.argv[2]);a=load(Path(sys.argv[3])/'LAB_G02_N7500.con')
rng=np.random.default_rng(20261223)
rows=[]
for ver in ['793','796']:
 m=MTF(next(root.glob('SCANtest'+ver+'-*'))/'inner/TargetDir/Cam_Ajst.dll',ver)
 for label,b,c in [('split_3750_3750',a,[3750,3750]),('linear_2x_7500',np.stack([np.interp(np.linspace(0,7499,15000),np.arange(7500),a[:,i]) for i in range(3)],axis=1).round().astype(np.uint8),[7500,7500])]:
  for case,v in [('exact',b),('blur_0.5px',gaussian_filter1d(b.astype(float),.5,axis=0).round().astype(np.uint8)),('noise_1DN',np.clip(b.astype(float)+rng.normal(0,1,b.shape),0,255).round().astype(np.uint8))]:
   x,z=m.go(v,b,counts=c,limit=25);r=dict(version=ver,scenario=label,signal=case,counts=c,**z);rows.append(r);print(r,flush=True);(out/'qa'/'dual_native.json').write_text(json.dumps(rows,indent=2))
