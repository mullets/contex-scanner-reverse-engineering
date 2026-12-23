"""Supplementary integrated diagnostic target, not a reconstruction of OEM art."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import black
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
OUT=Path(__file__).resolve().parents[1]/'folhas'
for n,f in [('D','DejaVuSans.ttf'),('DB','DejaVuSans-Bold.ttf')]:
 pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
p=OUT/'HAWK-G02_Perfil_AB_C_1000x150_R07.pdf';c=Canvas(str(p),pagesize=(1000*mm,150*mm))
def t(x,y,s,size=9,b=False):c.setFillColor(black);c.setFont('DB' if b else 'D',size);c.drawString(x*mm,y*mm,s)
def r(x,y,w,h):c.setFillColor(black);c.rect(x*mm,y*mm,w*mm,h*mm,fill=1,stroke=0)
def line(x,y,xx,yy):c.setStrokeColor(black);c.setLineWidth(.12*mm);c.line(x*mm,y*mm,xx*mm,yy*mm)
def cross(x,y):line(x-2,y,x+2,y);line(x,y-2,x,y+2)
t(12,138,'CAMP | HAWK-G02 R07 | REFERÊNCIA EXPERIMENTAL EM UMA LINHA',14,True)
t(12,131,'A, B e C interceptados simultaneamente | 1000 × 150 mm | linha de ensaio Y=75,000 mm | laboratório, NÃO OEM',9)
L,R=42.8,957.2
# A: two mirrored groups, central black bar at nominal boundaries
for x in (L,R):
 for k in range(-6,7):r(x+(2*k-.5)*.9144,66,.9144,18)
# B: same selected height crossing as G01. Baseline 72.375 -> target 75.000 yields 8 bars.
for k in range(16):
 x=62+k
 h=1.5+.15*k
 r(x,72.375,.5,h);r(1000-x-.5,72.375,.5,h)
# C: three bands traversing Y75. Different frequencies, separated by blank areas.
for x,w in [(155,1/3),(435,.4),(715,.5)]:
 for k in range(int(130/(2*w))):r(x+2*k*w,66,w,18)
 t(x,91,f'C | {w:.3f} mm | {1/(2*w):.3f} pares/mm',9,True)
for x,label in [(27,'A | 0,9144 mm'),(65,'B | 16 degraus'),(922,'A | 0,9144 mm'),(885,'B | 16 degraus')]:t(x,91,label,7,True)
# scanline cue ONLY outside optical sample area (a mark across target would ruin profile)
line(12,75,21,75);line(979,75,988,75);t(12,78,'Y75',7);t(979,78,'Y75',7)
cross(L,112);cross(R,112);line(L,112,R,112);t(475,116,'914,4 mm',10,True)
for x in (110,890):
 cross(x,25);cross(x,125);t(x+3,25,'Y0',7);t(x+3,125,'Y100',7)
cross(450,25);cross(550,25);line(450,25,550,25);t(475,28,'100 mm (X)',8,True)
t(12,8,'R07 | 23.12.2026 | posição SWU, escala Y de referência e resposta fotométrica OEM desconhecidas. Não gravar calibração.',8,True)
c.showPage();c.save();print(p)
