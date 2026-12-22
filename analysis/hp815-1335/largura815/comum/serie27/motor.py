from versao import *
import sys,struct as S,hashlib
from bus import Bus

from unicorn import *
from unicorn.x86_const import *
from pathlib import Path
import numpy as np
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=(folder/'CamAdjWz.dll').read_bytes()
assert sha(raw)==digest
pe=S.unpack_from('<I',raw,60)[0];base=S.unpack_from('<I',raw,pe+52)[0]
assert base==0x10000000
frame=0x210000
v,q,host,o=[frame+x for x in (0x24,0x244,0x5e0,0xa28)]
class Done(Exception):pass
def trial(rgb,short=False,optical=False,build=1335,status=48,sensor=0,ppi=421,cam=0,cycles=2,route="padrao",policy="model",sequence=None,fill=0,verbose=False,lengths=(32040,32040,0,0),token=1,index=0,variant=2,reinsert=True,select=False,refocus=None,level=None,source46=None,plate_delay=0,repeat=16,continue46=True,frames44=16,zoom=None,feedback=None,negative=None,patterns=None,bench=None):
 u=Uc(UC_ARCH_X86,UC_MODE_32)
 u.mem_map(0,0x1000,3);u.mem_map(0x100000,0x700000,3);u.mem_map(0x800000,0x100000)
 u.mem_map(base,0x40000,3)
 u.mem_write(base,raw[:4096])
 for j in range(5):
  tag,size,rva,n,p=S.unpack_from('<8sIIII',raw,pe+248+40*j)
  u.mem_write(base+rva,raw[p:p+n])
  if j==0:assert (tag.strip(b'\0'),rva,p,size)==(b'.text',4096,4096,0x2da22)
 u.mem_protect(base+4096,0x2e000,5)
 def get(p):return S.unpack('<I',u.mem_read(p,4))[0]
 def w(p,x):u.mem_write(p,S.pack('<I',x))
 def reg(x):return u.reg_read(x)
 def call(addr,this,*args):
  for i,x in enumerate([0x800000,*args]):w(0x700000+i*4,x)
  for k,x in [(UC_X86_REG_ESP,0x700000),(UC_X86_REG_ECX,this),(UC_X86_REG_FPCW,895)]:u.reg_write(k,x)
  try:u.emu_start(addr,0x800000,timeout=15000000)
  except Exception: print('error',hex(reg(UC_X86_REG_EIP)),hex(get(reg(UC_X86_REG_ESP))));raise
  assert reg(UC_X86_REG_EIP)==0x800000
  return reg(UC_X86_REG_EAX)
 def api(i,code):
  addr=0x810000+64*(i-0x2f000)
  w(base+i,addr);u.mem_write(addr,bytes.fromhex(code))
 api(0x2f2b4,'83ec08 d93c24 668b0424 660d000c 6689442402 d96c2402 db5c2404 d92c24 83c404 58 c3')
 for i in [0x2f280,0x2f2c4,0x2f1c4]:api(i,'31c0 c3')
 api(0x2f188,'89c8 c3')
 api(0x2f070,'c20400');api(0x2f078,'c21800')
 u.mem_write(0x1003572c,b'log\0')
 for i in (0x2f374,0x2f378,0x2f350,0x2f35c,0x2f358,0x2f370,0x2f368,0x2f360):api(i,'31c0 c3')
 api(0x2f2f4,'31c0 c21400')
 api(0x2f084,'c20400')
 api(0x2f364,'31c0 c3')
 bus=Bus();bus.fw.variant=variant
 gray=rgb.shape[1]==1
 lanes=[1] if gray else [0,1,2]
 modes=[];gates=[]
 source=rgb.copy()
 init=[]
 native={}
 def record(u,p,n,d):
  if p==0x10019daa and not native:
   native.update(size=get(q+0x38),count=get(q+0x24),mode=get(q+0x4c),first=bytes(u.mem_read(get(o+4),get(q+0x38))).hex())
  if p==0x1001a024 and "second" not in native:native.update(second=bytes(u.mem_read(reg(UC_X86_REG_EBP),get(q+0x38))).hex(),cams=get(reg(UC_X86_REG_ESP)+24))
  if p==0x1001a5ae and reg(UC_X86_REG_EBP)==o+52 and "delta" not in native:native.update(delta=reg(UC_X86_REG_ECX),limit=get(q+0x194))
  init.append([len(images),hex(p),*[reg(k) for k in (UC_X86_REG_EDI,UC_X86_REG_ESI,UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_EBP,UC_X86_REG_EFLAGS)],*[get(o+j) for j in (52,56,60,4052,4056,4060)]])
 for ptr in (0x10019daa,0x1001a024,0x1001a5ae,0x10019dc5,0x10019dcd,0x10019e9f,0x10019ea5,0x1001a057,0x1001a05f,0x1001a105,0x1001a10b,0x1001a5b3,itest,cond,err):
  u.hook_add(UC_HOOK_CODE,record,begin=ptr,end=ptr)
 stream=dict(window=None,scan=None,read=0);passes=[];option=[None];life=[];pages={};images=[];extern=[]
 def cmd(u,pc,size,d):
  sp=reg(UC_X86_REG_ESP)
  extern.append([hex(d),hex(get(sp))])
  if d==0x2f358:bus.control(d,[],b"")
  elif d in (0x2f350,0x2f370,0x2f378):
   args=[get(sp+12+i*4) for i in range(4 if d==0x2f378 else 1)]
   assert args[0]<4096
   payload=bytes(u.mem_read(get(sp+8),args[0]))
   bus.control(d,args,payload)
   if d==0x2f350:
    assert len(payload)==76 and int.from_bytes(payload[22:26],"big")==50400
    stream.update(window=int.from_bytes(payload[18:22],"big"),scan=None,read=0)
   if d==0x2f370:
    assert stream["window"] is not None and payload==bytes([252 if gray else 253])
    stream["scan"]=payload[0]
 for slot in (0x2f350,0x2f358,0x2f360,0x2f368,0x2f36c,0x2f370,0x2f374,0x2f378):
  entry=get(base+slot);u.hook_add(UC_HOOK_CODE,cmd,slot,begin=entry,end=entry)
 def observe(u,p,n,d):
  ptrs=[get(q+k) for k in (0x20,0x15c,0x160,0x164,0x188)]
  def stats(addr):
   if not addr:return None
   rawbuf=bytes(u.mem_read(addr,21360))
   if addr in pages:assert pages[addr]>=21360
   return [sha(rawbuf)[:16],rawbuf.count(0),pages.get(addr)]
  life.append([hex(p),len(images),get(q+0x154),get(q+0x1c),get(q+0x194),ptrs,[stats(addr) for addr in ptrs]])
 for point in [0x100207f0,0x1001fc74,0x10020979,0x10003d6b,0x10019b00,0x10019cbf,0x10019cc6,0x10019d0e]:
  u.hook_add(UC_HOOK_CODE,observe,begin=point,end=point)
 commands=[]
 def send(u,pc,size,user):
  ret,handle,p,l,t,k=S.unpack('<6I',u.mem_read(reg(UC_X86_REG_ESP),24))
  bus.request(l,t,k,bytes(u.mem_read(p,l)),True)
  if (t,k)==(131,4):
   assert l==1
   payload=bytes(u.mem_read(p,l))
   option[0]=payload[0]
   commands.append([hex(ret),len(bus.log),payload.hex(),get(q+0x154)])
 u.hook_add(UC_HOOK_CODE,send,begin=get(base+0x2f35c),end=get(base+0x2f35c))
 in46=[0];zoomed=[False];entered=[False];after=[False];signals=[];branch=[];reads=[];states=[];count_presence=[0]
 def device(u,pc,size,user):
  handle,buf,n,t,qual,out=S.unpack('<6I',u.mem_read(reg(UC_X86_REG_ESP)+4,24))
  reads.append((n,t,qual))
  if t==0:
   assert stream["scan"] in (252,253)
   stream["read"]+=1
   rgb[:]=source if sequence is None else sequence[(stream["read"]-1)%len(sequence)]
   stage=get(ui+0x198)
   if stage==44:entered[0]=True
   if stage==44 and bench is not None and bench.adjust and patterns:
    patterns[44]=patterns[45]=bench.turn()
    if bench.linked:source[:]=bench.capture()
   if stage==46:after[0]=True
   if stage==48 and any(t[0]=="target" for t in logs):zoomed[0]=True
   if refocus is not None and entered[0] and not (feedback is not None and zoomed[0]):rgb[:]=refocus
   if source46 is not None and after[0]:rgb[:]=source46
   if zoomed[0] and zoom is not None:rgb[:]=zoom
   if stage==54 and negative is not None:rgb[:]=negative
   if patterns is not None and stage in patterns:rgb[:]=patterns[stage]
   if (policy=="model" or (patterns is not None and stage in patterns)) and not (source46 is not None and after[0]):
    assert option[0] in [0,1]
    l,h,m,k=bus.bounds[-1][:4]
    rgb[:l]=0;rgb[h:10680+m]=0;rgb[10680+k:]=0
   if after[0] and level is not None:rgb[:10680]=level
   signals.append([len(images)+1,stage,get(host+0x248),*[sha(t.tobytes()) for t in (rgb[:10680],rgb[10680:])]])
   data=rgb.astype('u1').tobytes()
   images.append([option[0],get(q+0x154),sha(data),len(data),bytes(u.mem_read(buf,n)).count(0),*stream.values()])
  elif t==128:
   assert n==21 and qual==0
   caller=get(reg(UC_X86_REG_ESP))
   if caller==0x10028f7e:count_presence[0]+=1
   if get(ui+0x198)==46 and caller==0x10028f7e:in46[0]+=1
   presence=8 if count_presence[0]==1 or (reinsert and get(ui+0x198)==46 and in46[0]>plate_delay) else sensor
   states.append([hex(caller),status,presence,get(ui+0x198)])
   data=bytes([0,status])+bytes(4)+bytes([presence])+bytes(14)
  else:
   assert (n,t,qual)==(8,255,2)
   data=b''
  assert len(data)<=n
  bus.mode={253:7,252:9}[stream["scan"]]
  data=bus.read(n,t,qual,data)
  if t==255:assert S.unpack('>4H',data)==lengths
  u.mem_write(buf,data);w(out,len(data))
 u.hook_add(UC_HOOK_CODE,device,begin=get(base+0x2f364),end=get(base+0x2f364))
 api(0x2f114,'89c8 c3')
 api(0x2f258,'c3')
 w(base+0x2f2a0,get(base+0x2f258));api(0x2f29c,'31c0 c3')
 api(0x2f080,'8b44240c c21000')
 api(0x2f048,'31c0 c21000')
 api(0x2f04c,'31c0 c21800')
 api(0x2f07c,'b810000000 c20c00')
 u.mem_map(0x1000000,0x1000000,3);heap=0x1000000
 allocs=[]
 def runtime(u,pc,n,d):
  nonlocal heap
  sp=reg(UC_X86_REG_ESP)
  if pc==get(base+0x2f258):
   size=get(sp+4);allocs.append(size);pages[heap]=size
   if fill and get(sp) in (0x10020894,0x100208bc,0x100208e4,0x1001f9e6,0x1001fa0e,0x1001fa36):u.mem_write(heap,bytes([fill])*size)
   u.reg_write(UC_X86_REG_EAX,heap);heap+=(size+31)&~15
   assert heap<0x2000000,(hex(get(sp)),allocs[-8:],len(allocs))
  else:u.mem_write(get(sp+8),b'C:\\HP\\SCANtst6.exe\0')
 for slot in [0x2f258,0x2f07c]:
  pc=get(base+slot);u.hook_add(UC_HOOK_CODE,runtime,begin=pc,end=pc)
 u.mem_protect(0x800000,0x100000,5)
 u.hook_add(UC_HOOK_MEM_INVALID,lambda u,t,a,*args: print(hex(reg(UC_X86_REG_EIP)),hex(a),hex(get(reg(UC_X86_REG_ESP)))))
 def span(a,b):
  u.ctl_flush_tb()
  u.emu_start(a,b,timeout=15000000)
  if short and reg(UC_X86_REG_EIP)==0x10019d5e:raise Done
  assert reg(UC_X86_REG_EIP)==b,(hex(reg(UC_X86_REG_EIP)),reads)
 def setreg(k,x):u.reg_write(k,x)
 setreg(UC_X86_REG_ESP,frame);setreg(UC_X86_REG_FPCW,895)
 from launch import launch
 marks=[];turns=[]
 def marker(u,pc,n,d):
  if pc==0x1001a483:
   turns.append([len(passes),get(ui+0x198),reg(UC_X86_REG_EDX)-o,get(o+16),get(o+20)])
  if pc in (itest,cond,mark1,mark2,mark3,err):
   buf=get(q+0x188);lim=get(q+0x194)
   ax,cx,bx=[reg(r) for r in (UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_EBX)]
   index=bx if pc in (mark2,mark3) else ax
   peek=lambda i:u.mem_read(buf+i,1)[0] if i<lim else -1
   assert lim+10<=pages[buf]
   marks.append([len(passes),hex(pc),reg(UC_X86_REG_EBP)-o,index,cx,lim,peek(index),peek(cx),reg(UC_X86_REG_EFLAGS)&64])
 for addr in [0x1001a483,itest,cond,mark1,mark2,mark3,err]:u.hook_add(UC_HOOK_CODE,marker,begin=addr,end=addr)
 history=[];late=[]
 def event(pc,kind,ref,val):
  history.append([len(images),len(passes),hex(pc),kind,ref,val,get(o+16),get(o+20),get(o+52),get(o+60),get(o+4052),get(o+4060),get(q+0x158),get(o+76),get(o+4076)])
 def statewrite(u,access,addr,n,value,d):
  event(reg(UC_X86_REG_EIP),"write",addr-o,value&0xffffffff)
 u.hook_add(UC_HOOK_MEM_WRITE,statewrite,begin=o+12,end=o+23)
 def finalcheck(u,pc,n,d):
  sp=reg(UC_X86_REG_ESP)
  if pc==0x1001dd49:
   j=reg(UC_X86_REG_EBP)
   late.append([len(passes),j,*S.unpack('<4i',u.mem_read(o+4000*j+60,16)),reg(UC_X86_REG_EAX),get(q+0x48)])
  elif pc==0x1001ddb5:
   late[-1].extend([S.unpack('<d',u.mem_read(sp+20,8))[0],S.unpack('<d',u.mem_read(sp+12,8))[0],reg(UC_X86_REG_EAX)&255,S.unpack('<d',u.mem_read(o+0x4428,8))[0],S.unpack('<d',u.mem_read(o+0x4628,8))[0]])
  else:late[-1].append(hex(pc))
 for addr in [0x1001dd49,0x1001ddb5,0x1001dde6,0x1001dddd,0x1001ddeb]:u.hook_add(UC_HOOK_CODE,finalcheck,begin=addr,end=addr)
 def atstate(u,pc,n,d):
  event(pc,"pc",reg(UC_X86_REG_EDX)-o if pc==0x1001a483 else 0,reg(UC_X86_REG_EAX))
 for pc in [0x10019b00,0x10019b2f,0x10019b50,0x10019cbd,0x10019cc6,0x10019ccd,0x1001a45c,0x1001a461,0x1001a483,err,0x10019cd2,0x10019cd9,0x10019cfe,0x10019d07,0x10019d0e]:
  u.hook_add(UC_HOOK_CODE,atstate,begin=pc,end=pc)
 entry=launch(u,get,w,reg,setreg,api,span,frame,token,index)
 span(0x100038c9,0x10003a04)
 assert get(v+0x1bc)==token and get(frame+0x5180)==0x1002fc10
 assert [get(p) for p in (v,host+0x254,host+0x258,o+0x3ea0,o+0x3ea4,q+0x14)]==[0x10030150,o,q,q,v,v]
 assert [get(x) for x in (host+0x25c,q+0x154,q+0x158,q+0x194,o+0x3fb8)]==[1,1,0,0,0]
 # Simulated cached scanner inquiry pages, not fabricated camera vtable returns.
 w(v+0x1c0,0x380000);u.mem_write(0x380004,b'\x40');u.mem_write(0x380031,b'\x06')
 u.mem_write(0x380010,b'hp 815mfp       ')
 w(v+0x1c4,0x383000);u.mem_write(0x38301c,str(build).rjust(4,"0").encode());assert call(0x10028540,v)==build
 w(v+0x1c8,0x381000);u.mem_write(0x381013,b'\x02');u.mem_write(0x38101c,S.pack('>I',50400))
 if gray or route=="long":
  u.mem_write(0x381003,b'\x52')
  u.mem_write(0x381055,bytes([0 if gray else 1]))
 w(v+0x1d4,0x384000);u.mem_write(0x384024,S.pack(">I",256))
 w(v+0x1d0,0x382000);u.mem_write(0x382008,S.pack('>I',ppi))
 assert [call(get(get(v)+k),v) for k in [0,4,12,16]]==[2,6,1,0]
 def check():assert u.mem_read(base+4096,0x2e000)==raw[4096:0x2f000] and (folder/'CamAdjWz.dll').read_bytes()==raw
 check()
 trace=[]
 def watch(u,access,addr,n,value,user):
  trace.append((hex(reg(UC_X86_REG_EIP)),hex(addr-o),value))
 def step(u,p,n,user):
  trace.append((hex(p),reg(UC_X86_REG_EAX),reg(UC_X86_REG_ECX),hex(reg(UC_X86_REG_EFLAGS))))
 for off in (0x34,0x10,0x3c):u.hook_add(UC_HOOK_MEM_WRITE,watch,begin=o+off,end=o+off+3)
 for pc in (itest,cond,err,upper,0x10019d5e):
  u.hook_add(UC_HOOK_CODE,step,begin=pc,end=pc)
 ui=frame+0x51f0
 setreg(UC_X86_REG_ESP,frame)
 assert get(ui)==0x1002f770
 from inicio import setup
 ini=setup(u,api,get,reg,call,ui,host,q)
 assert get(ui+0x82e8)==host and get(ui+0x948)==q
 api(0x2f1b4,'b801000000c21800')
 params=[]
 def startthread(u,pc,n,d):
  params.append(S.unpack('<6I',u.mem_read(reg(UC_X86_REG_ESP)+4,24)))
 u.hook_add(UC_HOOK_CODE,startthread,begin=get(base+0x2f1b4),end=get(base+0x2f1b4))
 call(0x1000c1e0,ui,0)
 assert params==[(0x10003b30,ui+0x180,0,0,0,0)]
 assert get(ui+0x190)==host
 seen=[];frames=[];checks=[]
 def mark(u,p,n,d):
  seen.append(hex(p))
  if p==0x10019b00:
   modes.append((get(q+0x154),get(q+0x38),get(q+0x3c)))
   frames.append(sum(np.count_nonzero(np.frombuffer(u.mem_read(get(q+0x15c+k*4),21360),'u1')!=rgb[:,j]) for j,k in enumerate(lanes)))
  if p==cond:checks.append([get(o+52),get(o+60),get(o+4052),get(o+4060),reg(UC_X86_REG_EAX),reg(UC_X86_REG_ECX),reg(UC_X86_REG_EFLAGS)&64])
 
  if p==0x10003d6b and len(reads)==2:
   assert [get(q+0x24+j*4) for j in range(4)]==list(lengths)
   assert get(q+0x38)==21360 and get(q+0x3c)==64080,(get(q+0x154),get(q+0x38),get(q+0x3c),get(q+0x4c))
   for j,i in enumerate(lanes):
    assert bytes(u.mem_read(get(q+0x15c+i*4),21360))==rgb[:,j].astype('u1').tobytes()
 for pc in [cond,0x10003d6b,0x10003d30,0x10003fe0,0x100207f0,0x10020b00,0x10004630,0x100061a0,0x10019b00,0x10019dc3,0x1001a055,0x1001a47f,post,0x1001de20]:
  u.hook_add(UC_HOOK_CODE,mark,begin=pc,end=pc)
 # Two simulated threads with separate stacks. A waiting UI yields to one worker frame.
 w(0x700000,0x800000);w(0x700004,params[0][1]);setreg(UC_X86_REG_ESP,0x700000)
 worker=u.context_save()
 setreg(UC_X86_REG_ESP,0x680000);setreg(UC_X86_REG_ESI,ui)

 setreg(UC_X86_REG_EBX,get(ui+0x198))
 events=[]
 def stop_wait(u,p,n,d):
  if get(host+0x248) and (get(host+0x265)&255 or get(ui+0x198)==11):u.emu_stop()
 u.hook_add(UC_HOOK_CODE,stop_wait,begin=0x10012060,end=0x10012060)
 for i in (0x2f1bc,0x2f1c0,0x2f248):api(i,'89c8c20400')
 api(0x2f184,"89c8c20400");api(0x2f194,"89c8c20400")
 api(0x2f24c,'c3')
 api(0x2f044,'c20800');api(0x2f050,'c3');api(0x2f36c,'31c0c3');api(0x2f1b4,'c21800')
 clock=[0]
 def advance(u,p,n,d):
  clock[0]+=100
  setreg(UC_X86_REG_EAX,clock[0])
 u.hook_add(UC_HOOK_CODE,advance,begin=get(base+0x2f050),end=get(base+0x2f050))
 api(0x2f2e8,'c20c00')
 w(ui+0x8314,0x620000);w(0x620000,0x621000);w(0x621038,get(base+0x2f084))
 logs=[]
 def readflag(j):return u.mem_read(o+4000*j+0xfb8,1)[0]
 def rec(p,ad=-1,val=-1):
  branch.append([len(images),len(passes),get(ui+0x198),get(host+0x248),hex(p),get(q+0x158),*map(readflag,(0,1)),get(o+16),get(o+20),ad,val,get(host+0x238),get(host+0x23c),get(ui+0x25e8)&255])
 def flagwrite(u,t,addr,n,value,d):
  off=o+4000*d+0xfb8
  rec(reg(UC_X86_REG_EIP),d,(value>>(8*(off-addr)))&255)
 for j in (0,1):
  offset=o+4000*j+0xfb8
  u.hook_add(UC_HOOK_MEM_WRITE,flagwrite,j,offset,offset)
 for p in (0x10004944,0x10004951,0x1000495d,0x1000f744,0x1000f824,0x1000f7d9,0x1000f85b,0x1000f688,0x1000f50c,0x1000f56e,err,0x1001ddeb):
  u.hook_add(UC_HOOK_CODE,lambda u,pc,n,d:rec(pc),begin=p,end=p)
 origins=[]
 samples=[];writes=[];idx=[0]
 def pair(k):return S.unpack('<2d',u.mem_read(k,16))
 def iw(u,access,addr,n,value,user):
  if addr==o+52:
   origins.append((idx[0],hex(reg(UC_X86_REG_EIP)),value&0xffffffff))
  if idx[0]<3:writes.append([idx[0],hex(reg(UC_X86_REG_EIP)),hex(addr-o),n,hex(value & (2**(8*n)-1))])
 for j in (0,4000):
  for off,n in [(0x228,16),(0x258,16),(0xfa8,16),(0x34,4)]:
   u.hook_add(UC_HOOK_MEM_WRITE,iw,begin=o+j+off,end=o+j+off+n-1)
 u.hook_add(UC_HOOK_MEM_WRITE,iw,begin=o+16,end=o+23)
 def snapshot(u,p,n,d):
  if p==0x10019b00:idx[0]+=1
  if idx[0]>1 and p not in (0x1000c611,0x1000cbc0,0x10019d5e):return
  data=[idx[0],hex(p),get(o+16),get(o+20),reg(UC_X86_REG_EDI),get(q+0x48)]
  for j in (0,4000):data.extend([*pair(o+j+0x228),*pair(o+j+0x258),*S.unpack('<6i',u.mem_read(o+j+0x34,24))])
  data.extend([*pair(o+0xfa8),*pair(o+4000+0xfa8),*pair(ui+0x60),*pair(ui+0xa8),pair(o+0x4428)[0],pair(o+0x4628)[0]])
  data.extend([*pair(o+0x218),*pair(o+4000+0x218),*pair(ui+0x50),*pair(ui+0x98),*pair(ui+0x70),*pair(ui+0xb8)])
  samples.append(data)
  if short and p==0x10019d5e:u.emu_stop()
 for p in [0x10019b00,0x10019b50,0x10019cbf,0x10019cc6,0x10019ccd,err,post,0x10019cd4,0x10019cd9,0x10019cfe,0x10019d07,0x1001b20b,0x1001b216,0x1001b95e,0x1001b997,0x1001ba6a,0x1001ba87,0x1001baa7,0x1001bb89,0x1001cd83,0x1001cd8c,0x1001d76d,0x1001d7c4,0x10019d0e,0x10019d1f,0x10019d5e,0x1000c611,0x1000cbc0]:
  u.hook_add(UC_HOOK_CODE,snapshot,begin=p,end=p)
 def reason(u,p,n,d):
  if 0x100137b0<=get(reg(UC_X86_REG_ESP))<0x100139b0:logs.append([hex(p),hex(get(reg(UC_X86_REG_ESP)+4)),S.unpack("<4d",u.mem_read(reg(UC_X86_REG_ESI)+16,32))])
 u.hook_add(UC_HOOK_CODE,reason,begin=0x10022610,end=0x10022610)
 def diagnostic(u,p,n,d):logs.append([hex(p),reg(UC_X86_REG_EBP),reg(UC_X86_REG_EAX)&255])
 for p in (0x1000cc29,0x1000cc3b,0x1000cc48,0x1000cc64,0x1000cc84,0x1000cc96,0x1000cd7a,0x1000cda9,0x1000ed03):u.hook_add(UC_HOOK_CODE,diagnostic,begin=p,end=p)
 def probe(u,p,n,d):
  logs.append([hex(p),reg(UC_X86_REG_EAX)&255,get(q+0x1a8),get(q+0x198),sum(b!=0 for b in u.mem_read(get(q+0x160),10680))])
 for p in (0x10020380,0x10005d3e,0x10005d60,0x10005dbc,0x10005da9):
  u.hook_add(UC_HOOK_CODE,probe,begin=p,end=p)
 def export(u,p,n,d):
  sp=reg(UC_X86_REG_ESP);assert get(sp)==0x10005999
  setreg(UC_X86_REG_ESP,sp+48);setreg(UC_X86_REG_EIP,get(sp))
 u.hook_add(UC_HOOK_CODE,export,begin=0x1001ffd0,end=0x1001ffd0)
 def tick():
  nonlocal worker
  user=u.context_save();u.context_restore(worker)
  if get(host+0x40)&0xff00:span(0x10003f7e,0x800000)
  elif not events:span(params[0][0],0x10003f7e)
  else:
   span(0x10003f7e,0x10003d58);span(0x10003d58,0x10003f7e)
  worker=u.context_save();u.context_restore(user)
 # stop at presentation boundaries
 api(0x2f1b8,"89c8c20400")
 gui={0x10001c80:12,0x100011a0:4,0x10001100:4,0x1000c2a0:0,0x10007ca0:0,0x10012e60:8,0x100171c0:28,0x100141a0:8,0x1000bb60:0,0x1000bba0:0,0x1000bb00:0}
 for p in [*gui,0x1000eb72,0x1000eb98,0x1000ef6a,]:
  u.hook_add(UC_HOOK_CODE,lambda u,*a:u.emu_stop(),begin=p,end=p)
 def focus_button(u,p,n,d):
  if get(ui+0x198) in (44,45) and get(ui+0x25e8)&255 and not get(ui+0x19c) and get(ui+0x198)==reg(UC_X86_REG_EBP):u.emu_stop()
 u.hook_add(UC_HOOK_CODE,focus_button,begin=0x1000f56e,end=0x1000f56e)
 def advance_button(u,p,n,d):
  if get(ui+0x198) in (15,42) and get(ui+0x25e8)&255 and not get(ui+0x19c) and reg(UC_X86_REG_EFLAGS)&64:u.emu_stop()
 u.hook_add(UC_HOOK_CODE,advance_button,begin=0x1000f1de,end=0x1000f1de)
 setreg(UC_X86_REG_ECX,ui);w(0x680000,0x800000)
 setreg(UC_X86_REG_ESP,0x67fffc);w(0x67fffc,ui)
 pc=0x1000a9d0;setreg(UC_X86_REG_ESP,0x680000)
 steps=[]
 def route_trace(u,p,n,d):
  if p==0x1001106f:
   addr=ui+0x40+72*reg(UC_X86_REG_EDI)
   logs.append(["verdict",get(ui+0x198),reg(UC_X86_REG_EDI),hex(get(reg(UC_X86_REG_ESP))),reg(UC_X86_REG_EBX)&255,*S.unpack("<7d",u.mem_read(addr+16,56))])
  if p in (0x1000f50c,0x1000f354):
   logs.append(["focus",hex(p),get(q+0x158),*[S.unpack("<d",u.mem_read(host+k,8))[0] for k in (0x1d8,0x1b8,0x1e0,0x1c0)],get(ui+0x25e8)&255])
  if p==0x1001a024:logs.append(["aux",idx[0],get(q+0x154),[j for j in range(3) if reg(UC_X86_REG_EBP)==get(q+0x15c+4*j)]])
  if p==0x10019b00:passes.append([len(images),hex(get(reg(UC_X86_REG_ESP))),get(q+0x154)])
  if p in [0x10019cbf,0x10019cc6]:
   vbuf=np.frombuffer(u.mem_read(get(q+0x164),21360),"u1").copy()
   if p==0x10019cbf:previous[:]=vbuf
   else:
    vals,counts=np.unique(previous.astype(int)-vbuf,return_counts=True)
    passes[-1].append(dict(zip(map(str,vals),map(int,counts))))
  if p==0x10019ca7:logs.append(["lane",idx[0],get(q+0x154),[j for j in range(3) if get(o+4)==get(q+0x15c+4*j)]])
  if p in (0x1000c54b,0x1000c58a,0x1000c5c9,0x1000c5d5,0x1000c8eb):
   logs.append(['triagem',hex(p),reg(UC_X86_REG_EBP),[get(host+j) for j in [0x28c,0x290,0x29c,0x2a0]]])
  if p in (0x1001b20b,0x1001b216,err,cond,0x10019d07,0x10019d0e):
   gates.append((idx[0],hex(p),get(o+16),get(o+20),get(o+52),get(o+60),get(o+4052),get(o+4060),*pair(o+0x228),*pair(o+4552),reg(UC_X86_REG_EDI) if p==0x1001b20b else -1,*pair(o+4000+0x218),get(o+4064),get(q+0x48)))
  if p==0x1000b021:steps.append(get(ui+0x198))
  if p==0x1000cc22:
   addr=reg(UC_X86_REG_EDI)
   logs.append(['metrics',reg(UC_X86_REG_EBP),*S.unpack('<7d',u.mem_read(addr+16,56))])
  if p in (0x1000cd78,0x1000b021,0x10012c20):logs.append([hex(p),get(ui+0x198),get(reg(UC_X86_REG_ESP)+4) if p==0x10012c20 else reg(UC_X86_REG_EAX)&255])
 previous=np.zeros(21360,"u1")
 for p in (0x1001106f,0x1000f50c,0x1000f354,0x10019b00,0x10019cbf,0x10019cc6,0x1001a024,0x10019ca7,0x1001b20b,0x1001b216,err,0x10019d07,0x10019d0e,0x1000c54b,0x1000c58a,0x1000c5c9,0x1000c5d5,0x1000c8eb,cond,0x1000b021,0x1000cc22,0x1000cd78,0x10012c20):u.hook_add(UC_HOOK_CODE,route_trace,begin=p,end=p)
 dial=[0]
 def permit(u,p,n,d):
  j=get(ui+0x198)
  if p==0x1000e81c:
   if j!=37 or j!=reg(UC_X86_REG_EBP):return
   vals=(*pair(o+cam*4000+0x228),*pair(o+cam*4000+0xfa8))
   btn=get(ui+0x25e8)&255
   logs.append(["coarse",j,*vals,btn])
   if btn:u.emu_stop()
   elif bench is not None:source[:]=bench.fine(vals,[1,0,1,1],None)
   return
  if j==48 and j==reg(UC_X86_REG_EBP) and feedback is not None and not (get(ui+0x25e8)&255):
   residual=pair(ui+0x8190)[1]
   assert abs(residual)<2 and abs(dial[0])<18 and abs(residual-logs[-1][2])<1e-7
   dial[0]+=1 if residual>0 else -1
   logs.append(["ajuste",residual,dial[0]])
   source[:]=feedback(1+dial[0]/10000)
  if j in (38,52,53) and reg(UC_X86_REG_EBP)==j:
   vals=(*pair(o+cam*4000+0x228),*pair(o+cam*4000+0xfa8))
   flags=[u.mem_read(host+cam+off,1)[0] for off in (0xf8,0xfc,0x100,0x104)]
   limits=S.unpack('<3d',u.mem_read(host+0xe0,24))
   btn=get(ui+0x25e8)&255
   logs.append(['fine',j,*vals,*flags,*limits,btn])
   if bench is not None and not btn:
    source[:]=bench.fine(vals,flags,limits)
  if get(ui+0x25e8)&255 and j==reg(UC_X86_REG_EBP):
   logs.append(['click',hex(p),j,get(ui+0x19c)])
   u.emu_stop()
 for ad in (0x1000fd09,0x10010e18,0x1000e81c):
  u.hook_add(UC_HOOK_CODE,permit,begin=ad,end=ad)
 def swu(u,p,n,d):
  logs.append(['target',get(ui+0x198),S.unpack('<d',u.mem_read(reg(UC_X86_REG_ECX),8))[0]])
 u.hook_add(UC_HOOK_CODE,swu,begin=0x1000fe64,end=0x1000fe64)
 for k in range(1100):
  u.ctl_flush_tb()
  u.emu_start(pc,0x800000,timeout=7000000)
  pc=reg(UC_X86_REG_EIP)
  if verbose:print(hex(pc),get(host+0x270),get(host+0x25c),get(host+0x248),get(ui+0x198),get(ui+0x19c),hex(get(host+0x264)),reads[-1:],logs[-1:])
  if pc==0x800000 and steps[-1]==17 and select:
   select=False
   logs.append(["select",cam,get(ui+0x25e8)&255,get(ui+0x1a0),get(ui+0x1a4)])
   pc=0x100114a0 if cam else 0x10011420
   setreg(UC_X86_REG_ESP,0x680000);setreg(UC_X86_REG_ECX,ui)
  elif pc==0x800000 and len(steps)<32 and steps[-1] in (1,2,3,4,5,6,7,8,9,10,11,13,15,17,18,19,35,36,39,43,46,47,51):
   logs.append(["botao",get(ui+0x198),get(ui+0x19c),get(ui+0x25e8)&255])
   if not (get(ui+0x25e8)&255) or (steps[-1]==46 and not continue46):break
   pc=0x10007200;setreg(UC_X86_REG_ESP,0x680000);setreg(UC_X86_REG_ECX,ui)
  elif pc in gui:
   sp=reg(UC_X86_REG_ESP);setreg(UC_X86_REG_ESP,sp+4+gui[pc]);pc=get(sp)
  elif pc in (0x1000fd09,0x10010e18,0x1000e81c):
   sp=reg(UC_X86_REG_ESP)
   setreg(UC_X86_REG_ECX,ui);setreg(UC_X86_REG_ESP,sp-4);w(sp-4,pc);pc=0x10007200
  elif pc==0x1000f56e:
   sp=reg(UC_X86_REG_ESP)
   logs.append(["focus_next",get(ui+0x198),get(ui+0x25e8)&255,get(ui+0x19c)])
   setreg(UC_X86_REG_ECX,ui);setreg(UC_X86_REG_ESP,sp-4);w(sp-4,pc);pc=0x10007200
  elif pc==0x1000f1de:
   if not u.mem_read(ui+0x25e8,1)[0] or get(ui+0x19c):break
   sp=reg(UC_X86_REG_ESP)
   assert reg(UC_X86_REG_EFLAGS)&64
   setreg(UC_X86_REG_ECX,ui);setreg(UC_X86_REG_ESP,sp-4);w(sp-4,0x1000f075);pc=0x10007200
  elif pc==0x1000ef6a:
   user=u.context_save();u.context_restore(worker)
   w(0x700000,0x800000);w(0x700004,params[0][1]);setreg(UC_X86_REG_ESP,0x700000)
   span(params[0][0],0x10003f7e);worker=u.context_save();u.context_restore(user)
   pc+=2;setreg(UC_X86_REG_ESP,reg(UC_X86_REG_ESP)+4)
  elif pc==0x10012060:
   cmd=get(host+0x248)
   try:tick()
   except Done:check();return samples,writes
   events.append([cmd,get(host+0x238),get(host+0x23c)])
   if steps[-1] in (37,38,48,52,53,54) and len([t for t in signals if t[1]==steps[-1]])>=24:break
   if steps[-1] in (44,45) and len([l for l in logs if l[0:2]==["focus","0x1000f50c"]])>=frames44:break
   if steps[-1]==46 and len(events)>=repeat and events[-repeat:]==[events[-1]]*repeat and events[-1][0] in (1,2) and events[-1][cam+1]==2*events[-1][0]:
    logs.append(['repeat',repeat,events[-1]]);break
   if get(host+0x248) or events.count([1,1,0])>=4:break
  elif pc in (0x1000eb72,0x1000eb98):
   tick();setreg(UC_X86_REG_ESP,reg(UC_X86_REG_ESP)+4);pc+=2
  else:break
 check()
 assert frames and frames[0]==0,(steps,hex(pc),modes,frames)
 logs.append(["83_04",commands])
 logs.append(["postprocess_deltas",list(map(int,frames))])
 return dict(branch=branch,signals=signals,marks=marks,turns=turns,sensorlog=states,events=events,fin=[hex(get(reg(UC_X86_REG_ESP))),get(ui+0x25e8)&255,get(ui+0x19c),get(q+0x158),get(host+0x248)],ini=ini,params=params,late=late,history=history,rows=bus.rows,native=native,entry=entry,bounds=bus.bounds,ff=bus.ff,init=init,wire=bus.wire,passes=passes,life=life,images=images,transport=bus.events,extern=extern),writes,(bus.log,origins,modes,gates),steps,[S.unpack("<d",u.mem_read(host+k,8))[0] for k in (0x1d8,0x1b8,0x1e0,0x1c0)],get(host+0x270),[get(ui+0x1a0),get(ui+0x1a4)],hex(pc),get(ui+0x19c),events,logs,states,checks,sha((folder/'CamAdjWz.dll').read_bytes())
if __name__=='__main__':
 from perfis import raster
 print(trial(raster(1200,float(sys.argv[1]),'con'),verbose=True))
