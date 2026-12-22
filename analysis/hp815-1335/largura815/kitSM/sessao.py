"""Emula os quatro pedidos de imagem, passando as matrizes entre as duas bancadas."""
from fechar import *
from requisicao import Coleta,PIC,DEV
from diagSM.janela import Ensaio,G as TBUF

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'gammaFW'))
import gamma
class Transporte:
 def __init__(s):
  s.worker=t=Ensaio()
  t.preparar(38,0,3,identificar=True)
  t.presenca=0x12
  t.w(TBUF+0x1638,DEV)
  t.w(TBUF+0x152c,1)
  assert t.r(0x464f94)==0
  t.call(0x423a00,0x757000,ecx=TBUF,until=0x41e9b5)
  assert t.cmd[-1]==('scanScan',1,b'\0')
  (janela,)=[a for a in t.cmd if a[0]=='scanSetWindow']
  assert st.unpack_from('>HHIIII',janela[-1],10)==(200,200,40800,1,9600,19200)
  s.idwin=janela[-1].hex()
  assert t.r(0x464f94)==1
  s.base=t.heap
  s.log=[]
 def herdar(s,sm,ini):
  # A identificação e a junção x86 rodam em instâncias próprias. Importar os dois resultados.
  t=s.worker
  assert sm.read(Z+0x508,1)==b'\x01' and ini in range(10)
  t.write(PIC+0x4a8,sm.read(Z+0x508,1))
  t.w(0x464f94,ini)
 def capturar(s,sm,k,w,contador,m=None):
  t=s.worker;v=m is not None
  if v:
   ptr=o+0x16ecd8+72*(k-1)
   t.write(ptr,sm.read(ptr,72))
  t.heap=s.base
  t.run(k,v)
  fa,*before,lut,janela,scan=t.cmd
  assert fa[:-1]==('scanSend',250,2) and st.unpack('<6I',fa[-1])==(w,w,w,0,0,0)
  assert janela[:2]==('scanSetWindow',79) and scan==('scanScan',1,b'\0')
  movimentos=[x for x in before if x[0]=='scanObjectPosition']
  assert all(x[1:3]==(1,0) and len(x[-1])==0 for x in movimentos)
  before=[x for x in before if x[0]!='scanObjectPosition']
  assert [x[:-1]for x in before]==([('scanWriteBuffer',1,7,0)]if v else [])
  assert t.gamma==1.0 and lut[:-1]==('scanSend',3,0) and lut[-1]==gamma.send
  if v:assert before[0][-1]==st.pack('>9h',*sum(m.tolist(),[])),(before,m)
  j=len(s.log);row=gamma.rows[j].copy()
  assert st.unpack_from('>HHIIII',janela[-1],10)==(424,424,3960,1200+contador,9600,8400)
  assert t.r(0x464f94)==contador
  rx=bytearray.fromhex(row['janela'])
  # Comparação independente com o comando de referência, exceto o contador de linha em Y.
  st.pack_into('>I',rx,18,1200+contador)
  assert bytes(rx)==janela[-1]
  row.update(WB0107=before[0][-1].hex() if v else '',FA02=fa[-1].hex(),janela=janela[-1].hex(),SEND03_sha256=sha(lut[-1]))
  fw,table=gamma.run(row,'R24' if v else 'SM')
  assert bytes(LUT)==table and fw['branco']==(214*w+127)//255
  reg=dict(posicionamentos=len(movimentos),modo=k,verificacao=v,eventos=t.events,janela=row['janela'],WB=row['WB0107'],FA=row['FA02'],gama=t.gamma,tabela=sha(lut[-1]),firmware=fw)
  s.log.append(reg)
  return np.array([int(i)for i in fw['matriz'].split()]).reshape(3,3).T
if __name__=='__main__':
 s=Memoria();s.abrir()
 t=Transporte()
 data=json.loads(Path('../gammaR24/portas.jsonl').read_text().splitlines()[6])
 for j in range(4):
  k=j%2+1
  m=data['modos'][k-1]
  q=np.array(m['Q'])
  s.write(o+0x16ecd8+72*(k-1),np.array(m['M']).tobytes())
  t.capturar(s,k,[255,276,254,276][j],j+1,q if j>=2 else None)
 print(s.terminar(data['modos']))
