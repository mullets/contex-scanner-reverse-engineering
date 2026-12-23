from pathlib import Path
import fitz
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]; F=ROOT/'folhas';out=ROOT/'CAMP_Hawk_G36_Folhas_R07_Preview.png'
W,H=2300,1660
img=Image.new('RGB',(W,H),'#e9e9e7');d=ImageDraw.Draw(img)
reg='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def f(n,b=False):return ImageFont.truetype(bold if b else reg,n)
d.text((45,30),'CAMP  |  HAWK-EYE G36',font=f(40,True),fill='#162929')
d.text((45,83),'Folhas de diagnóstico · R07 · Visualização reduzida — não imprimir esta imagem',font=f(24),fill='#333b3b')
def draw(k,x,y,width,maxh,title,subtitle):
 p=next(F.glob('HAWK-'+k+'*'));doc=fitz.open(p);pg=doc[0];factor=min(width/pg.rect.width,maxh/pg.rect.height);pix=pg.get_pixmap(matrix=fitz.Matrix(factor,factor),alpha=False)
 im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
 d.text((x,y),title,font=f(27,True),fill='#172929')
 d.text((x,y+34),subtitle,font=f(20),fill='#4a5050')
 Y=y+65;img.paste(im,(x,Y));d.rectangle((x-1,Y-1,x+im.width,Y+im.height),outline='#828888',width=2)
 return Y+im.height
x=45;y=145
for k,t,s in [('G02','G02 · Novo perfil integrado A–B–C','1000 × 150 mm · R07 · Laboratório'),('G01','G01 · Geometria','1000 × 150 mm · R06'),('F01','F01 · Foco','1020 × 160 mm · R01'),('C01','C01 · Uniformidade tonal','1066,8 × 220 mm · R01')]:
 y=draw(k,x,y,1550,350,t,s)+24
draw('P01',1640,145,615,1100,'P01 · Prova A4','210 × 297 mm · R01')
d.text((1640,1110),'Ordem recomendada:',font=f(27,True),fill='#172929')
for i,t in enumerate(['1. Conferir P01 na gráfica.','2. Provar F01 e G01.','3. G02: teste de perfil integrado.','4. C01: uniformidade, não IT8.']):d.text((1640,1160+i*42),t,font=f(22),fill='#333b3b')
d.text((45,1610),'Prévia em escala reduzida. Os cinco PDFs vetoriais em tamanho real estão dentro do ZIP.',font=f(22),fill='#333b3b')
img.save(out); print(out)
