"""Execute SM3185 original stage-name dispatcher. This is NOT OnNext or the full wizard."""
import sys,json
from pathlib import Path
from native_color import VM,O,SP,PC,AX
class LogVM(VM):
 def __init__(self,exe):super().__init__(exe);self.logs=[]
 def hook(self,u,p,size,d):
  if p==0x41da20:
   sp=u.reg_read(SP);self.logs.append(self.c(self.r(sp+4)).decode('ascii','replace'))
  return super().hook(u,p,size,d)
if __name__=='__main__':
 exe,out=sys.argv[1:];v=LogVM(exe);r=[]
 for n in range(52):
  v.logs=[];v.w(O+0x6e98,n)
  try:v.call(0x43f050);z=None
  except Exception as e:z=str(e)
  r.append(dict(id=n,logs=v.logs,fault=z))
 Path(out).write_text(json.dumps(r,indent=2));print('\n'.join(str(x['id'])+' '+str(x['logs'])+' '+str(x['fault']) for x in r))
