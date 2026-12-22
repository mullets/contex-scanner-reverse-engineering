from bus import *
def calculate(fw,ppi=421,baseppi=421,width=50400,option=0,scan=253,variant=2):
 u=fw.u
 io={};counts={}
 def inp(u,p,s,d):return io.get(p,0)
 def out(u,p,s,v,d):
  io[p]=v;counts[p]=counts.get(p,0)+1
 hooks=[u.hook_add(UC_HOOK_INSN,fn,None,1,0,i) for fn,i in [(inp,UC_X86_INS_IN),(out,UC_X86_INS_OUT)]]
 sp=0x81000;win=0x577bc
 put(u,0x4939c,baseppi);put(u,0x59854,option)
 put(u,0x1033c,0x62000)
 put(u,0x47c90,4);put(u,0x3746c,scan)
 put(u,sp,0x70000,variant)
 u.reg_write(UC_X86_REG_ESP,sp)
 run(u,0x47a63c,0x70000)
 u.reg_write(UC_X86_REG_ESP,sp)
 run(u,0x42f82c,0x42f852)
 assert get(u,0x57834)==0
 u.reg_write(UC_X86_REG_ESI,1)
 run(u,0x42f8b1,{253:0x42fa6f,252:0x42f9d4}[scan])
 task=get(u,sp-4)
 u.reg_write(UC_X86_REG_EBP,sp-12)
 run(u,0x4aac5b,0x4ab326 if scan==253 else 0x4aae7e)
 assert task==get(u,0x5f034)
 # Model the decoded SET WINDOW fields, then let firmware copy them.
 u.mem_write(0x5445e,S.pack('<HH',ppi,ppi));put(u,0x54464,0,0,width)
 run(u,0x476efc,0x476f1d);run(u,0x476f22,0x476f65)
 run(u,0x4ab3c3 if task==8192 else 0x4aaf1b,0x4ab3db if task==8192 else 0x4aaf32)
 mode=get(u,win+32)
 assert mode=={253:7,252:9}[scan]
 assert get(u,win+20)==width
 def go(a,b):
  u.reg_write(UC_X86_REG_ESP,sp)
  u.reg_write(UC_X86_REG_ESI,win)
  u.emu_start(a,b,count=16000000)
  assert u.reg_read(UC_X86_REG_EIP)==b,hex(u.reg_read(UC_X86_REG_EIP))
 go(0x48415c,0x484189)
 pair=lambda p:list(S.unpack('<2H',u.mem_read(p,4)))
 ends=pair(0x59894)+pair(0x5deb0)
 go(0x4841d8,0x484223)
 for h in hooks:u.hook_del(h)
 return [scan,task,mode,ppi,baseppi,option,variant,*ends,*pair(0x575b0),*pair(0x575a8),get(u,0x5df54),get(u,0x57834),counts.get(0x8003)]
