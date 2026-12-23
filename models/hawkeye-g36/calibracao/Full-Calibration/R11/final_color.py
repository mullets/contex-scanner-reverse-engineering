"""R11 input extracted by original detector and used in native colour tests."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'R10'))
from it8_native import window,run
exe,r10,r11,out=sys.argv[1:]
res=[]
for rev,pdf in [('R10',r10),('R11',r11)]:
 a=window(pdf,203.2,200,.67*25.4,25.4);v=run(exe,a,200);v.update(rev=rev,case='linear');assert v['ok'];res.append(v)
r10a,r11a=[np.array(z['patches']) for z in res]
diff=np.abs(r10a-r11a)
print('R10 vs R11',len(diff),diff.max(),(diff.max(1)==0).sum())
# Store R11 as selected by colour_suite and native_color CLI.
res[1]['case']='linear';Path(out).write_text(json.dumps(res,indent=2))
