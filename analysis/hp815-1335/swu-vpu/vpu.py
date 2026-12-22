from motor import *
from audit import a,raster,csv
import inspect
s=inspect.getsource(trial)
s=s.replace(' samples=[];', ''' def measure(u,p,n,d):
  sp=reg(UC_X86_REG_ESP)
  camera=get(sp+0x44)
  side=get(sp+0x28)
  def dbl(x):return S.unpack('<d',u.mem_read(x,8))[0]
  val=o+4000*camera+0xfa8+8*side
  if p==0x1001d6c3:
   running[:]=[max(1,dbl(reg(UC_X86_REG_EDX)+0x8a8)/2),dbl(val)]
  if p==0x1001d729:
   delta=dbl(sp+0x88)
   running[0]=max(running[0],delta)
   pct=100*delta/running[0]
   if pct>5:running[1]+=pct
   rows.append([camera,side,reg(UC_X86_REG_ECX),delta,running[0],pct,running[1]])
  if p==0x1001d773:
   rows[-1].extend([dbl(val),abs(dbl(val)-running[1])])
 for p in (0x1001d6c3,0x1001d729,0x1001d773):
  u.hook_add(UC_HOOK_CODE,measure,begin=p,end=p)
 samples=[];''')
exec(s)
with open('vpu.csv','w') as h:
 w=csv.writer(h);w.writerow('perfil origem_experimental camera lado i diferenca divisor porcentagem soma dll erro'.split())
 for name,x in [('R03',raster(1200,.06,'con')),('HP',a.astype('u1').reshape(-1,3))]:
  for g in (None,1):
   rows=[];running=[]
   z=x.copy()
   if g is None:z[:10680]=0
   trial(z,short=True,probe_origin=g)
   w.writerows([[name,g or 'semA',*r] for r in rows])
