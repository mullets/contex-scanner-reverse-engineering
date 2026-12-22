from validar import *
from audit import raster,csv
import inspect
s=inspect.getsource(trial)
s=s.replace('def trial(rgb,','def trial(rgb,after,').replace("data=rgb.astype","data=(after if get(ui+0x198)==14 else rgb).astype")
s=s.replace("   if not u.mem_read(ui+0x25e8", "   if get(host+0x248)==9 and events.count([9,19,0])<5:\n    pc=0x1000f075;continue\n   if not u.mem_read(ui+0x25e8")
exec(s)
with open('troca.csv','w') as h:
 w=csv.writer(h);w.writerow('perfil etapas foco contador diagnosticos pc solicitada comandos sondas leituras'.split())
 x=raster(1200,.06,'con')
 for n,z in [('branco',np.full_like(x,255)),('papel',np.where(x>0,195,0).astype('u1')),('zero',np.zeros_like(x))]:
  w.writerow([n,*trial(x,z)]);h.flush()
