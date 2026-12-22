from validar import *
from audit import raster,a,csv
import inspect
s=inspect.getsource(trial)
s=s.replace(' logs=[]',''' logs=[]
 def snapshot(u,p,n,d):
  def pair(x):return S.unpack('<2d',u.mem_read(x,16))
  logs.append([hex(p),get(ui+0x198),*pair(o+0x228),*pair(o+4000+0x228),*pair(ui+0x50),*pair(ui+0x98)])
 for p in (0x1001a5dc,0x1001a863,0x10004a70,0x1000c6f0,0x1000c611,0x1000eb32,0x1000f0ae,0x1000cbc0):
  u.hook_add(UC_HOOK_CODE,snapshot,begin=p,end=p)''')
exec(s)
with open('origem.csv','w') as h:
 w=csv.writer(h);w.writerow('perfil pc etapa analise_A0 analise_A1 analise_B0 analise_B1 tela_A0 tela_A1 tela_B0 tela_B1'.split())
 for name,x in [('R03',raster(1200,.06,'con')),('HP',a.astype('u1').reshape(-1,3))]:
  for r in trial(x)[-2]:
   if len(r)==10:w.writerow([name,*r])
  h.flush()
