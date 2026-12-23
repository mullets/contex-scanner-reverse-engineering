"""Strict simulated ctx_ldr transport: execute real SM wrappers, capture arguments.
No driver installed, no physical I/O. Unknown imports abort rather than returning success."""
import sys,struct,json
from pathlib import Path
from native_color import VM,O,STACK,STOP,SP,PC,AX,CX
from unicorn.x86_const import *
class Bus(VM):
 def __init__(self,exe,paper=True,ready=True,scan_error=0):
  super().__init__(exe);self.paper=paper;self.ready=ready;self.scan_error=scan_error;self.events=[]
  self.sc=O+0x20000;self.table=O+0x30000;self.handle=0x1234
  self.w(self.sc,self.table);self.w(self.sc+0x240,self.handle)
  self.w(self.table+4,O+0x31000);self.u.mem_write(O+0x31000,b'\xb8\x06\0\0\0\xc3') # assumed gen 6
  self.w(self.table+8,O+0x31010);self.u.mem_write(O+0x31010,b'\xb8'+struct.pack('<I',O+0x32000)+b'\xc3');self.u.mem_write(O+0x32000,b'HC68A   \0')
  self.w(self.sc+0x24c,O+0x33000)
 def hook(self,u,p,size,d):
  name=self.api.get(p,'')
  if not name.startswith('scan'):return super().hook(u,p,size,d)
  sp=u.reg_read(SP);a=lambda i:self.r(sp+i*4);ret=a(0);assert a(1)==self.handle
  v=0;rec={'function':name,'return_address':hex(ret)}
  if name=='scanTestUnitReady':v=0 if self.ready else 2
  elif name=='scanObjectPosition':
   rec['args']=[a(2),a(3)];self.paper=False
  elif name=='scanScan':
   rec['payload']=bytes(u.mem_read(a(2),a(3))).hex();v=self.scan_error or (0 if self.paper and self.ready else 2)
  elif name=='scanGetLastAsc':v=0x3a00 if not self.paper else 0x4000 if self.scan_error else 0x0401
  elif name=='scanSend':
   rec.update(payload_length=a(3),selector=a(4),qualifier=a(5))
   # 4209e0 pushes six-byte payload length as the third argument and qualifier/type separately.
   rec['args']=[a(i) for i in range(2,6)]
   rec['payload6']=bytes(u.mem_read(a(2),6)).hex()
   # Captured but never applied to a physical scanner.
   v=0 if self.ready else 2
  elif name=='scanRead':
   rec['args']=[a(i) for i in range(2,7)]
   # 4333d0 is a status selector; response under an explicitly artificial model.
   u.mem_write(a(2),bytes([0,0x31 if self.paper else 0,0,0,0,0,0,0]));v=0 if self.ready else 2
  elif name=='scanSendDiagnostic':
   rec['args']=[a(i) for i in range(2,5)];rec['payload']=bytes(u.mem_read(a(2),a(3))).hex();v=0 if self.ready else 2
  elif name=='scanSetWindow':
   rec['length_or_selector']=a(3);rec['payload_prefix']=bytes(u.mem_read(a(2),64)).hex();v=0 if self.ready else 2
  else:raise RuntimeError('unmodeled transport',name)
  rec['return']=v;self.events.append(rec);u.reg_write(AX,v);u.reg_write(SP,sp+4);u.reg_write(PC,ret)
 def fullret(self,addr,*args,cx=None):
  self.call(addr,*args,cx=self.sc if cx is None else cx)
  return self.u.reg_read(AX)
def test(exe,case,paper,ready,err):
 b=Bus(exe,paper,ready,err);r={};fault=None
 try:
  r['ready']=b.fullret(0x434560)
  r['status_byte']=b.fullret(0x4333d0)&255
  # white/black levels packed by code in CPCAidedBasicCalibration.
  for off,v in zip([0x498,0x4a0,0x4a8,0x4d0,0x4d8,0x4e0],[230.,225.,220.,15.,16.,17.]):b.u.mem_write(O+off,struct.pack('<d',v))
  b.w(O+0x163c,b.sc);r['basic_payload']=b.fullret(0x4209e0,cx=O)
  r['scan']=b.fullret(0x434b90,0xe0)
  r['remove']=b.fullret(0x432f50)
  r['status_after_remove']=b.fullret(0x4333d0)&255
  r['scan_after_remove']=b.fullret(0x434b90,0xe0)
 except Exception as e:fault=str(e)
 return dict(case=case,ready_input=ready,paper_input=paper,err_input=err,results=r,events=b.events,fault=fault)
if __name__=='__main__':
 exe,out=sys.argv[1:];r=[test(exe,*z) for z in [('nominal',True,True,0),('paper_absent',False,True,0),('not_ready',True,False,0),('camera_error',True,True,2)]]
 Path(out).write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
