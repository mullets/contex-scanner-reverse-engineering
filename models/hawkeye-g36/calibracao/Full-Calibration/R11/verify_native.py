"""Test the actual verification comparison branches with injected threshold and measured Delta E.
Threshold is a scenario input, not a recovered Hawk factory tolerance."""
import sys,struct,json
from pathlib import Path
from native_color import VM,O,PC
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EBX
def verify(exe,entry,offset,fail_pc,pass_pc,measured,limit):
 v=VM(exe);u=v.u;v.u.mem_write(O+offset,struct.pack('<d',measured));u.mem_write(O+0x1df0,struct.pack('<d',limit));u.reg_write(UC_X86_REG_EBX,O)
 def stop(u,p,n,d):u.emu_stop()
 for p in (fail_pc,pass_pc):u.hook_add(UC_HOOK_CODE,stop,begin=p,end=p)
 u.emu_start(entry,0x300000,count=25)
 return 'warning' if u.reg_read(PC)==fail_pc else 'no_warning' if u.reg_read(PC)==pass_pc else hex(u.reg_read(PC))
if __name__=='__main__':
 exe,out=sys.argv[1:];r=[]
 for a,off,fail,ok in [(0x449c57,0x2758,0x449c6d,0x449cd5),(0x449d44,0x2768,0x449d5e,0x449def)]:
  for m,l in [(4.,5.),(5.,5.),(5.1,5.),(20.,10.),(50.,10.)]:
   r.append(dict(entry=hex(a),measured=m,limit=l,result=verify(exe,a,off,fail,ok,m,l)))
 Path(out).write_text(json.dumps(r,indent=2));print(r)
