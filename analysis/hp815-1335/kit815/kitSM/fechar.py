"""Fim da rotina de cor, transporte isolado em RAM. Nenhum acesso ao hardware."""
from preparar import *
class Memoria(Assistente):
 def api(s,u,p,n,d):
  slot=p-stop-0x1000+0x455000 if p<0x302000 else p
  name=imports.get(slot,'');sp=s.get(SP);ret=s.r(sp);arg=lambda j:s.r(sp+4*j)
  r=pop=0
  if name=='scanRead':
   assert arg(3)==21 and arg(4)==0x80
   s.write(arg(2),bytes(6)+b'\x08'+bytes(14))
   if arg(6):s.w(arg(6),21)
   s.eventos.append(['READ80',21])
  elif name=='scanWriteBuffer':
   raw=s.read(arg(2),arg(6))
   assert (arg(3),arg(4),len(raw))==(1,7,18)
   s.memoria[arg(5):arg(5)+18]=raw
   s.eventos.append(['WB0107',arg(5),raw.hex()])
  elif name=='scanSend':
   assert (arg(4),arg(5))==(0xfd,5)
   s.eventos.append(['FD05',s.read(arg(2),arg(3)).rstrip(b'\0').decode('ascii')])
   s.persistido=bytes(s.memoria)
  elif name=='GetLocalTime':
   s.write(arg(1),st.pack('<8H',2026,12,2,22,9,0,0,0));pop=4
  elif name in ('GetDateFormatA','GetTimeFormatA'):
   val=b'22/12-2026\0' if name=='GetDateFormatA' else b'09:00:00\0'
   assert arg(6)>=len(val);s.write(arg(5),val);r=len(val);pop=24
  elif p in (0x452306,0x45234e,0x452348):
   if p==0x452306:s.cadeia=s.string(arg(1))
   elif p==0x45234e:s.cadeia+=s.string(arg(1))
   else:
    r=0x753000;s.write(r,s.cadeia+b'\0')
   pop=4
  else:return super().api(u,p,n,d)
  s.set(AX,r);s.set(SP,sp+4+pop);s.set(PC,ret)
 def terminar(s,rows):
  s.eventos=[];s.memoria=bytearray(36);s.persistido=None
  for a in (0x452306,0x45234e,0x452348):s.u.hook_add(UC_HOOK_CODE,s.api,begin=a,end=a)
  s.w(Z+0x2e8,0x456500);s.w(Z+0x2e8+0x1c0,s.r(s.dev+0x1c0))
  assert s.read(Z+0x1284,1)==bytes(1)
  s.base();s.bloco(0x43f811,0x43fb2a)
  assert s.read(Z+0x1284,1)==bytes(1)
  assert s.persistido and s.persistido==bytes(s.memoria)
  for j,row in enumerate(rows):
   assert s.persistido[18*j:18*(j+1)]==st.pack('>9h',*sum(row['Q'],[]))
  assert [i[0]for i in s.eventos]==['READ80','WB0107','READ80','WB0107','FD05']
  return dict(eventos=s.eventos,memoria_sha256=sha(s.persistido),terminal=hex(s.get(PC)),destino='RAM simulada')
if __name__=='__main__':
 s=Memoria();s.abrir()
 for k in (1,2):s.call(0x40b1b0,k,ecx=o)
 print(s.terminar([dict(Q=np.diag([256]*3).tolist())]*2))
