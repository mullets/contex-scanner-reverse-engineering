from smcore import *
import csv,paginas
Z=0x720000
PIC=Z+0x60
DEV=PIC+0x288
class Coleta(SM):
 def api(s,u,p,n,d):
  a=(p-stop-0x1000+0x455000) if p<0x302000 else p
  name=imports.get(a,'')
  sp=s.get(SP);arg=lambda j:s.r(sp+4*j);v=pop=0
  if name in ('scanSetWindow','scanScan'):
   s.cmd.append((name,arg(3),s.read(arg(2),arg(3))))
  elif name=='scanSend':
   s.cmd.append((name,arg(4),arg(5),s.read(arg(2),arg(3))))
  elif name=='scanRead':
   assert arg(3)==21
   s.write(arg(2),bytes(6)+b'\x08'+bytes(14))
   if arg(6):s.w(arg(6),21)
  elif name=='scanGetHardwareType':v=s.hw
  elif name=='GetModuleFileNameA':
   buf=b'C:\\HP\\SM.exe\0';s.write(arg(2),buf);v=len(buf)-1;pop=12
  elif name=='Sleep':pop=4
  elif name=='scanObjectPosition':s.cmd.append((name,arg(2),arg(3),b''))
  elif name=='scanWriteBuffer':s.cmd.append((name,arg(3),arg(4),arg(5),s.read(arg(2),arg(6))))
  elif a==0x4552d4:
   assert arg(1)==0x4339a0 and arg(2)==Z+0x4660
   s.w(0x160000,stop,arg(2))
   s.set(SP,0x160000);s.set(PC,arg(1));return
  elif a in (0x4393b0,0x43a960):pass
  elif name=='PeekMessageA':pop=20
  else:return super().api(u,p,n,d)
  s.set(AX,v);s.set(PC,s.r(sp));s.set(SP,sp+4+pop)
 def preparar(s,prod=38,placa=0,hw=3,identificar=False):
  pages,count=paginas.pagina(prod,placa)
  s.events=[];s.mov=[]
  def watch(u,t,a,sz,v,d):
   s.mov.append((hex(s.get(PC)),hex(a),sz,v))
  s.u.hook_add(UC_HOOK_MEM_WRITE,watch,begin=PIC+0xa81,end=PIC+0xa81)
  for a in [0x4393b0,0x43a960]:
   s.u.hook_add(UC_HOOK_CODE,s.api,begin=a,end=a)
  s.cmd=[];s.hw=hw
  assert s.call(0x401db0,ecx=PIC)==PIC
  assert s.r(DEV)==0x456500
  ident,conf,c3,c4=0x760000,0x760200,0x760400,0x760600
  s.w(DEV+0x1c0,ident,0,conf,0,c3,c4)
  s.write(ident+4,b'\x2d');s.write(ident+0x31,b'\x06');s.write(ident+0x20,b'1335')
  for addr,page in zip((conf,c3,c4),(0xc1,0xc3,0xc4)):s.write(addr,pages[page])
  s.w(Z+0x1bf0,PIC,o)
  s.w(Z+0x1e70,DEV)
  s.write(Z+0x12a0,st.pack('<3d',*[float(s.string(p)) for p in (0x45e558,0x45e548,0x45e550)]))
  # Folha identificada como classe 2. Matriz identidade só como controle de transporte.
  if not identificar:s.write(PIC+0x4a8,b'\x01')
  for k in (1,2):s.call(0x40b1b0,k,ecx=o)
  for addr in [0x440b50,0x43ef70,0x43ddb0,0x4339a0,0x402050,0x402770,0x42dc70,0x42ed70,0x42f910]:
   def evt(u,p,n,d):
    sp=s.get(SP);s.events.append(hex(p))
    if p==0x402050:assert s.r(sp+4)==1
    if p==0x42dc70:s.gamma=s.dd(sp+4)[0]
   s.u.hook_add(UC_HOOK_CODE,evt,begin=addr,end=addr)
 def run(s,modo,ver):
  s.cmd=[];s.events=[]
  s.w(Z+0x5aa0,(0x13 if ver else 0x1c)+2*(modo-1))
  s.call(0x43ef70 if ver else 0x440b50,modo,ecx=Z,until=0x402ac8)
def salvar(nome, dados):
 with open(nome+'.csv','w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,fieldnames=list(dados[0]),lineterminator='\n')
  w.writeheader()
  w.writerows(dados)

def testar():
 # Uma ocorrência explícita do deslocamento no construtor e duas no preparo da leitura.
 for off,targets in [(0xa81,[0x401f49,0x4028d2,0x402915]),(0xae1,[])]:
  assert [0x401000+m.start() for m in re.finditer(re.escape(st.pack('<I',off)),raw[0x1000:0x55000])]==targets
 prof=[]
 for prod in (38,39):
  for placa in range(19):
   pp,n=paginas.pagina(prod,placa)
   c1=pp[0xc1]
   assert len(c1)==116 and c1[0x42]==79
   dpi=int.from_bytes(pp[0xc3][8:12],'big')
   assert dpi==424 and n==4096
   prof.append(dict(produto=prod,placa=placa,janela=c1[0x42],classe=c1[0x44],dpi=dpi,canal=n))
 salvar('perfis',prof)
 rows=[]
 for prod,placa,hw,ctrl in [(38,0,3,0),(39,18,3,0),(38,0,1,0),(38,0,3,1)]:
  s=Coleta();s.preparar(prod,placa,hw)
  base=s.heap
  if ctrl:s.write(PIC+0xa81,b'\x01') # Controle isolado de entrada, só na primeira captura.
  for i,(m,v) in enumerate(((1,False),(2,False),(1,True),(2,True)),1):
   # O transporte é truncado após SCAN. Reutilizar o espaço reservado para os pixels.
   s.heap=base
   flag=s.read(PIC+0xa81,1)[0]
   s.run(m,v)
   assert s.mov==[('0x401f47',hex(PIC+0xa81),1,0)]+[('0x402913',hex(PIC+0xa81),1,0)]*i
   assert s.events==[('0x43ef70' if v else '0x440b50'),'0x43ddb0','0x4339a0','0x402050','0x402770','0x42dc70','0x42ed70','0x42f910']
   fa,*before,lut,window,scan=s.cmd
   assert fa[:-1]==('scanSend',250,2)
   assert [c[:-1] for c in before]==([('scanWriteBuffer',1,7,0)] if v else [])
   assert lut[:-1]==('scanSend',3,0) and window[:2]==('scanSetWindow',79) and scan==('scanScan',1,b'\x00')
   assert len(lut[-1])==12288 and lut[-1]==lut[-1][:4096]*3
   w=window[-1]
   dx,dy,x,y,larg,alt=st.unpack_from('>HHIIII',w,10)
   rows.append(dict(produto=prod,placa=placa,hw=hw,controle=ctrl,ordem=i,rotina=s.events[0],modo=m,
     A81=flag,gamma=s.gamma,FA02=fa[-1].hex(),WB0107=before[0][-1].hex() if v else '',
     canal_sha256=sha(lut[-1][:4096]),SEND03_sha256=sha(lut[-1]),bytes=len(lut[-1]),
     dpi_x=dx,dpi_y=dy,x=x,y=y,largura=larg,altura=alt,composicao=w[33],bits=w[34],janela=w.hex(),scan=scan[-1].hex()))
 salvar('capturas',rows)
 variacao=[]
 for controle in (0,1):
  s=Coleta();s.preparar()
  if controle:s.write(DEV+0x3c,b'\x01')
  for i in range(1,13):
   s.call(0x42eb40,3960,1200,9600,8400,ecx=DEV)
   variacao.append(dict(controle=controle,chamada=i,y=s.r(DEV+0x1f0)))
 salvar('variacao',variacao)
 print(len(prof),'perfis,',len(rows),'inícios de aquisição,',len(variacao),'variações de Y.')
if __name__=='__main__':testar()
