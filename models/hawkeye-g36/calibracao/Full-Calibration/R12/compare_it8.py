"""Check the unchanged chart through the native IT8 detector and RGB sampler."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'R10'))
from it8_native import window,run
exe,r11,r12,out=sys.argv[1:]
r=[]
for rev,p in [('R11',r11),('R12',r12)]:
 d=run(exe,window(p,203.2,200,.67*25.4,25.4),200);d['rev']=rev;assert d['ok'];r.append(d)
a,b=[np.array(d['patches']) for d in r];assert a.shape==(288,3) and np.array_equal(a,b)
Path(out).write_text(json.dumps(dict(equal=np.array_equal(a,b),patches=len(a),max_abs=int(abs(a-b).max()),r11=r[0],r12=r[1]),indent=2))
