"""Native matrix calculation and native Delta E after simulated re-acquisition."""
import json,sys
from pathlib import Path
import numpy as np
from native_color import run,reference
exe,ref,alternate,source,out=sys.argv[1:]
rows=reference(ref);other=reference(alternate)
data=json.load(open(source));raw=np.array(next(k for k in data if k['rev']=='R11' and k['case']=='linear')['patches'])
# The PDF is a digitally encoded colour stimulus. These transfer curves are hypothetical sensor responses.
v=raw/255
lin=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)*214
r=[]
for cfg,x,rr in [('PDF_DN',raw,rows),('linear_sensor_214',lin,rows),('linear_sensor_255',lin*255/214,rows),('gamma_1.6',v**1.6*214,rows),('linear_offset_mix',lin@np.array([[.9,.04,.01],[.02,.93,.03],[.05,.02,.9]])+np.array([7.,4.,3.]),rows),('alternate_lot',lin,other),('mirrored',np.r_[raw[:264].reshape(12,22,3)[:,::-1].reshape(264,3),raw[-24:][::-1]],rows),('flat',np.full_like(raw,100),rows)]:
 for mode in [0,1]:
  a=run(exe,rr,x,mode);s={k:v for k,v in a.items() if k not in ('measured','reference')};s.update(case=cfg,profile=['NTSC','sRGB'][mode])
  if a.get('datasets')==288:
   m=a['measured'];ref2=a['reference'];sel=[i for i,q in enumerate(m) if not q['name'].startswith('GS') and int(q['name'][1:])<13 and int(q['name'][1:])%4!=0]
   dd=np.linalg.norm(np.array([q['Lab'] for q in m])-np.array([q['Lab'] for q in ref2]),axis=1)
   s.update(independent_delta_E=float(dd[sel].mean()),n_delta_sel=len(sel),mean_all=float(dd.mean()))
   M=np.array(a['object_doubles'][:9]).reshape(3,3);s['matrix']=M.tolist()
   if a.get('fault') is None and np.isfinite(M).all() and np.linalg.norm(M)<100:
    for orient,b in [('row',x@M.T),('column',x@M)]:
     z=run(exe,rr,np.clip(b,0,255),mode)
     s['rescan_'+orient]=z.get('mean_delta_E')
  r.append(s);print(cfg,mode,s.get('mean_delta_E'),s.get('rescan_row'),s.get('rescan_column'),s.get('fault'),flush=True);Path(out).write_text(json.dumps(r,indent=2))
