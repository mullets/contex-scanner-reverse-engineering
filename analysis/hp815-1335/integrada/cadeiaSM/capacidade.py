"""Ensaios do leitor de capacidades do Scanner Maintenance, com a mesma R24."""
from integrar import *
def tarefa(x):
 tam,codigo,curva=x
 with fitz.open('../alvo/CAMP_HP815_4200_Contex_R24.pdf') as doc:
  p=doc[0].get_pixmap(dpi=200,colorspace=fitz.csGRAY,clip=fitz.Rect(34*72,0,42*72,8*72))
  t0=np.frombuffer(p.samples,'u1').reshape(1600,1600)
 g=abrir_json('../cadeia27/direto050')['pp']['final']
 s=Assistente();s.abrir()
 c1=s.r(s.dev+0x1c8);s.write(c1+3,bytes([tam]));s.write(c1+0x44,bytes([codigo]))
 reg=identificar(s,resposta(curva)[projetar(t0,g,1,[0,0])])
 assert reg['ok']
 val=s.call(0x42f690,ecx=s.dev)
 cap=s.call(0x41dca0,ecx=G)&255
 assert val==(codigo if tam>=61 else 1) and cap==int(val>=2)
 s.base()
 s.bloco(0x4355c0,0x4355f3 if cap else 0x43640e)
 flag=s.read(Z+0x508,1)[0]
 s.bloco(0x435cb3,0x435cc2 if cap else 0x435d1a)
 prox='0x19' if cap else hex(s.r(Z+0x5aa0))
 assert flag==cap and prox==('0x19' if cap else '0x9')
 return [tam,codigo,reg['versao'],val,cap,flag,prox]
if __name__=='__main__':
 with open('capacidade.csv','w') as f:
  w=csv.writer(f);w.writerow('tamanho_C1_3 C1_44 versao_R24 retorno_42F690 retorno_41DCA0 indicador_508 destino'.split())
  for tam,v in [(60,2),(61,0),(61,1),(61,2),(65,2),(65,3),(65,4)]:
   row=tarefa((tam,v,'rgb'));print(row,flush=True);w.writerow(row)
