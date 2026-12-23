from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import black, HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import math
OUT=Path(__file__).resolve().parents[1]/'folhas';OUT.mkdir(exist_ok=True)
for name,f in [('D','DejaVuSans.ttf'),('DB','DejaVuSans-Bold.ttf')]:
 pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+f))
p=OUT/'HAWK-G01_Geometria_1000x150_R06.pdf'
c=Canvas(str(p),pagesize=(1000*mm,150*mm));c.setTitle('CAMP HAWK-G01 R06 - geometria experimental - nao OEM')
def txt(x,y,t,s=8,b=False):
 c.setFillColor(black);c.setFont('DB' if b else 'D',s);c.drawString(x*mm,y*mm,t)
def rect(x,y,w,h):c.setFillColor(black);c.rect(x*mm,y*mm,w*mm,h*mm,fill=1,stroke=0)
def line(x,y,X,Y,w=.12):c.setStrokeColor(black);c.setLineWidth(w*mm);c.line(x*mm,y*mm,X*mm,Y*mm)
def cross(x,y):
 line(x-2,y,x+2,y);line(x,y-2,x,y+2)
def bars(x,y,span,w):
 for i in range(int(span/(2*w))):rect(x+2*i*w,y,w,7)
left,right=42.8,957.2
txt(12,140,'CAMP | HAWK-G01 R06 | GEOMETRIA MONOCÂMERA — PROTÓTIPO',14,True)
txt(12,133,'1000 × 150 mm | campo nominal 914,4 mm | escala 100% | NÃO É FOLHA OEM | não usar para gravar calibração',9)
# Reference centers physically independent of edge bands, and marks across field.
for x in (left,right):
 cross(x,116)
line(left,116,right,116,.10);txt(478,119,'914,4 mm',10,True)
# Symmetric centered bars; width .9144 is a diagnostic hypothesis, not OEM SWU.
for y,w in [(99,.5),(87,.9144),(75,1.0)]:
 for x in (left,right):
  for k in range(-6,7):rect(x+(2*k-.5)*w,y,w,7)
 txt(75,y+8,f'A | {w:.4g} mm preto/branco',8)
 txt(878,y+8,f'{w:.4g} mm | A',8)
# B stair rows mirrored exactly (distance 8 mm from edge to nearest bar).
x0=left+8
for k in range(16):
 x=x0+k
 h=1.5+.15*k
 rect(x,43,.5,h);rect(1000-x-.5,43,.5,h)
txt(left-10,51,'B | 16 degraus / 0,15 mm',8,True)
txt(right-48,51,'B | 16 degraus / 0,15 mm',8,True)
# vertical scale crosses: 100 mm apart, both interior; avoid focus bars.
for x in (135,865):
 cross(x,25);cross(x,125)
 txt(x+3,25,'Y0',7);txt(x+3,125,'Y100',7)
# three independent focus bands across three positions, each 130mm.
for x in (200,435,670):
 txt(x,106,'C | foco relativo (não OEM)',9,True)
 for y,w in [(94,1/3),(80,.4),(66,.5)]:
  bars(x,y,130,w);txt(x,y-3,f'{w:.3f} mm / {1/(2*w):.3f} pares/mm',7)
# 100mm independent horizontal center distance
for x in (450,550):cross(x,25)
line(450,25,550,25,.1);txt(475,28,'100 mm (X)',8,True)
txt(12,8,'R06 | 23.12.2026 | Medir o impresso; validar primeiramente em leitura passiva. Padrão de largura SWU OEM não confirmado.',8,True)
c.showPage();c.save()
print(p)
