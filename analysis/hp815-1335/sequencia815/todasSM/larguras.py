"""Teste da janela ativa em dois modos e controle de redução indevida da impressão."""
from entrada import *
from marcador import run
import csv
def extrair(w,caso,di=200):
 x,y,b,h=janela(w,2)[1]
 ratio=40/42 if caso=='reduzida' else 1.
 # O eixo médio do papel coincide com o eixo do transporte.
 offset=(42*ratio-w)/2
 with fitz.open('../alvo/CAMP_HP815_4200_Contex_R24.pdf') as doc:
  def get(a,top,l,hh,n):
   rect=fitz.Rect((offset+a)*72/ratio,top*72/ratio,(offset+a+l)*72/ratio,(top+hh)*72/ratio)
   s=di/72*ratio
   p=doc[0].get_pixmap(matrix=fitz.Matrix(s,s),clip=rect,colorspace=fitz.csRGB if n==3 else fitz.csGRAY)
   v=np.frombuffer(p.samples,'u1').reshape(p.height,p.width,n)
   r=np.full((round(hh*di),round(l*di),n),255,'u1')
   r[:p.height,:p.width]=v[:r.shape[0],:r.shape[1]]
   return r
  carta=get(x/1200,y/1200,b/1200,h/1200,3)
  if caso=='corte_lateral':
   assert w==42
  pc,_,_,_,log,calls=test(carta,di)
  tag=''
  if di==200:
   z=get(w-8,0,8,8,1)[:,:,0]
   if caso=='corte_lateral':z[:,-200:]=255
   tag=run(24,caso,z)[-1]
  return [w,caso,di,x/1200,(x/1200+offset)/ratio,tag,pc,len(calls),log[-1].decode('latin1') if log else '']
if __name__=='__main__':
 pane(24)
 with open('larguras.csv','w') as f:
  wr=csv.writer(f);wr.writerow('largura_ativa_pol folha dpi origem_janela_pol inicio_no_pdf_pol marcador200 pc medias evento'.split())
  for w,caso in ((42,'integral'),(40,'integral'),(42,'corte_lateral'),(42,'reduzida')):
   for di in (100,200,421):
    r=extrair(w,caso,di);wr.writerow(r);print(r,flush=True)
