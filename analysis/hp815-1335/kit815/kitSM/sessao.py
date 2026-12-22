"""Emula os quatro pedidos de imagem, passando as matrizes entre as duas bancadas."""
from fechar import *
from requisicao import Coleta
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'gammaFW'))
import gamma
class Transporte:
 def __init__(s):
  s.worker=Coleta()
  s.worker.preparar(38,0,3)
  s.base=s.worker.heap
  s.log=[]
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
  assert [x[:-1]for x in before]==([('scanWriteBuffer',1,7,0)]if v else [])
  assert t.gamma==1.0 and lut[:-1]==('scanSend',3,0) and lut[-1]==gamma.send
  if v:assert before[0][-1]==st.pack('>9h',*sum(m.tolist(),[])),(before,m)
  j=len(s.log);row=gamma.rows[j].copy()
  assert st.unpack_from('>HHIIII',janela[-1],10)==(424,424,3960,1200+contador,9600,8400)
  assert janela[-1].hex()==row['janela']
  row.update(WB0107=before[0][-1].hex() if v else '',FA02=fa[-1].hex(),janela=janela[-1].hex(),SEND03_sha256=sha(lut[-1]))
  fw,table=gamma.run(row,'R24' if v else 'SM')
  assert bytes(LUT)==table and fw['branco']==(214*w+127)//255
  reg=dict(modo=k,verificacao=v,eventos=t.events,janela=row['janela'],WB=row['WB0107'],FA=row['FA02'],gama=t.gamma,tabela=sha(lut[-1]),firmware=fw)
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
