"""Strict execution of original SM 3185 wizard handler, NOT a Windows/MFC run.
Injected scanner state and limited UI stubs. Stops on any unknown external dependency.
No physical scanner, no writes, and no claim of completed calibration.
"""
import sys,struct,json,platform,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'R11'))
from transport_native import Bus
from native_color import O,SP,PC,AX,CX
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import *
class Wizard(Bus):
 def __init__(self,exe,paper):
  super().__init__(exe,paper,True,0);self.route=[];self.ui=[];self.log=[];self.positioned=False;self.clock_ms=0
  self.w(O+0x29ac,self.sc)
  # The handler uses an embedded scanner/control object at +0x300.
  # Its true class is not recovered; inject a separately identified test double.
  self.w(O+0x300,self.table)
  self.w(O+0x300+0x240,self.handle)
  self.w(O+0x300+0x24c,O+0x33000)
  # Hypothetical one camera and feature enabled; exact original virtual
  # methods must be recovered from a real initialized driver object.
  for off,val in [(0,1),(0x10,1)]:
   entry=O+0x31020+off
   self.w(self.table+off,entry)
   self.u.mem_write(entry,b'\xb8'+struct.pack('<I',val)+b'\xc3')
  # type method of embedded object: injected generation 6, only for comparison.
  # Both vtables use synthetic gen/ID, as in the prior transport experiments.
  # Log all OnNext dispatches; stop at any unsupported MFC or firmware call.
  self.targets=struct.unpack('<50I',self.u.mem_read(0x450014,200))
  for p in set(self.targets)|{0x44e9e0,0x44eadb,0x44f003}:
   self.u.hook_add(UC_HOOK_CODE,self.route_hook,begin=p,end=p)
  for p in (0x4611cc,0x46126e,0x461268):
   self.u.hook_add(UC_HOOK_CODE,self.ui_hook,begin=p,end=p)
 def route_hook(self,u,p,size,d):
  self.route.append(dict(pc=hex(p),state=self.r(O+0x6e98)))
 def ui_hook(self,u,p,size,d):
  sp=u.reg_read(SP);ret=self.r(sp);arg=self.r(sp+4)
  # These thunks are only used as dialog-control lookups/actions in this run.
  # They do not model MFC state or any physical operation.
  if p==0x4611cc:
   value=O+0x35000;n=4
  elif p==0x46126e:value=1;n=4
  else:value=0;n=0
  self.ui.append(dict(thunk=hex(p),caller=hex(ret),arg=arg if n else None,value=value))
  u.reg_write(AX,value);u.reg_write(SP,sp+4+n);u.reg_write(PC,ret)
 def hook(self,u,p,size,d):
  name=self.api.get(p,'')
  # Hypothetical position result: the native wait at 0x437437 accepts
  # 0x30/31; emit 0x30 after command 1, distinguish initial absence.
  if name.startswith('scan') and self.r(u.reg_read(SP)+4)!=self.handle:
   raise RuntimeError('uninitialized scanner handle',name,hex(self.r(u.reg_read(SP)+4)),hex(self.r(u.reg_read(SP))))
  if name=='scanObjectPosition':
   self.positioned=True
  if name=='scanRead' and self.positioned:
   sp=u.reg_read(SP);arg=lambda i:self.r(sp+i*4);ret=arg(0)
   u.mem_write(arg(2),bytes([0,0x30,0,0,0,0,0,0]))
   self.events.append(dict(function=name,return_address=hex(ret),simulated_status=0x30,return_=0))
   u.reg_write(AX,0);u.reg_write(SP,sp+4);u.reg_write(PC,ret);return
  if name=='Sleep':
   sp=u.reg_read(SP);ret=self.r(sp);ms=self.r(sp+4);self.clock_ms+=ms
   self.ui.append(dict(api=name,caller=hex(ret),elapsed_ms=self.clock_ms))
   u.reg_write(SP,sp+8);u.reg_write(PC,ret);return
  if name in ('PeekMessageA','Beep'):
   sp=u.reg_read(SP);ret=self.r(sp);value=0 if name=='PeekMessageA' else 1
   n=20 if name=='PeekMessageA' else 8
   self.ui.append(dict(api=name,caller=hex(ret),value=value))
   u.reg_write(AX,value);u.reg_write(SP,sp+4+n);u.reg_write(PC,ret);return
  if p==0x41da20:
   sp=u.reg_read(SP);self.log.append(self.c(self.r(sp+4)).decode('ascii','replace'))
  return super().hook(u,p,size,d)
def attempt(exe,state,paper):
 v=Wizard(exe,paper);v.w(O+0x6e98,state);fault=None
 try:v.call(0x44e9e0,count=5000000)
 except Exception as e:fault=repr(e)
 return dict(state_in=state,state_out=v.r(O+0x6e98),paper_in=paper,pc=hex(v.u.reg_read(PC)),fault=fault,invalid=v.errors,route=v.route,ui=v.ui,transport=v.events,log=v.log)
if __name__=='__main__':
 exe,out=sys.argv[1:];r=[]
 # Calibration related states only. Independent entry probes, not sequential replay.
 for n in list(range(8,23))+list(range(25,32))+list(range(34,40)):
  for paper in ([True,False] if n==8 else [True]):
   d=attempt(exe,n,paper);r.append(d);print(n,paper,d['state_out'],d['pc'],d['fault'],d['route'],flush=True)
   Path(out).write_text(json.dumps(dict(environment={'platform':platform.platform(),'wine':shutil.which('wine'),'qemu':shutil.which('qemu-system-i386'),'usb_bus':Path('/dev/bus/usb').exists(),'kvm':Path('/dev/kvm').exists()},attempts=r),indent=2))
