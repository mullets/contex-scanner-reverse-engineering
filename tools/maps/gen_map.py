from PIL import Image, ImageDraw, ImageFont
import sys
HL={109:'Vcc',110:'RESET',111:'P1.7',112:'TXD1',115:'CLK2',116:'Vss',118:'RXD1',129:'RXD0',131:'TXD0',132:'P2.7'}
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
fs=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11)
fb=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
def run(src,rot,sides,dimples,out):
    im=Image.open(src).convert('RGB'); W,H=im.size
    if rot=='cw0': f=lambda p:p
    elif rot=='r180': im=im.rotate(180); f=lambda p:(W-p[0],H-p[1])
    elif rot=='ccw90': im=im.rotate(90,expand=True); f=lambda p:(p[1],W-p[0])
    d=ImageDraw.Draw(im); W2,H2=im.size; cx,cy=W2/2,H2/2
    # sides: list of 4 ((x0,y0),(x1,y1)) in ORIGINAL coords, pin order
    n=0
    for si,(a,b) in enumerate(sides):
        a=f(a);b=f(b)
        for k in range(33):
            n+=1; t=k/32; x=a[0]+(b[0]-a[0])*t; y=a[1]+(b[1]-a[1])*t
            ox,oy=x-cx,y-cy; L=(ox*ox+oy*oy)**.5
            if n in HL:
                d.ellipse((x-6,y-6,x+6,y+6),outline=(255,0,0),width=3)
                lx,ly=x+ox/L*0,y
                dx,dy=(ox,oy)
                if si in(0,2): tx=x-70 if si==0 else x+14; ty=y-8
                else:
                    lv=[n for n in HL if n>=100]; i=sorted(lv).index(n) if n in lv else 0; ty=(y-30-(i%3)*20) if si==3 else y+16; tx=x-30; d.line((x,y-6,x,ty+18),fill=(255,255,0),width=1)
                d.text((tx,ty),f'{n} {HL[n]}',fill=(255,255,0),font=font,stroke_width=2,stroke_fill=(0,0,0))
            elif n%5==0 or n in(1,33,34,66,67,99,100):
                d.ellipse((x-3,y-3,x+3,y+3),outline=(0,255,255),width=1)
                if si in(0,2): tx=x-30 if si==0 else x+10; ty=y-6
                else: tx=x-8; ty=y-24 if si==3 else y+8
                d.text((tx,ty),str(n),fill=(0,255,255),font=fs,stroke_width=1,stroke_fill=(0,0,0))
    for (p,kind) in dimples:
        x,y=f(p); c=(255,0,255) if kind=='pin1?' else (255,160,0)
        d.ellipse((x-22,y-22,x+22,y+22),outline=c,width=3)
        d.text((x+26,y-10),'PIN1 (inferido)' if kind=='pin1?' else 'ejetor',fill=c,font=font,stroke_width=2,stroke_fill=(0,0,0))
    d.text((10,10),'IC2 upright (texto legivel). Pino 1 = 1o pino abaixo do canto marcado, contagem anti-horaria',fill=(255,255,255),font=font,stroke_width=2,stroke_fill=(0,0,0))
    d.rectangle((8,H2-60,W2-8,H2-8),fill=(0,0,0)); d.text((14,H2-56),'Vermelho: 109 Vcc,110 RESET,111 P1.7,112 TXD1,115 CLK2,116 Vss,118 RXD1,129 RXD0,131 TXD0,132 P2.7',fill=(255,255,0),font=fs); d.text((14,H2-38),'Lados: 1-33 esq(cima->baixo) | 34-66 base(esq->dir) | 67-99 dir(baixo->cima) | 100-132 topo(dir->esq)',fill=(0,255,255),font=fs)
    im.save(out); print(out,im.size)
# c_16 original coords; pin order: right col bottom->top, top row right->left, left col top->bottom, bottom row left->right
run('c_16.png','r180',[((1085,940),(1085,190)),((995,85),(232,85)),((100,200),(100,945)),((215,1050),(1000,1050))],
    [((920,865),'pin1?'),((910,215),'ej'),((235,870),'ej')],'mapa_cpu_foto16a938d3_upright.png')
# c_fd original coords; pin order: top row right->left, left col top->bottom, bottom row left->right, right col bottom->top
run('c_fd.png','ccw90',[((690,122),(180,122)),((108,188),(108,700)),((170,775),(685,775)),((752,705),(752,195))],
    [((640,240),'pin1?'),((200,235),'ej'),((190,685),'ej')],'mapa_cpu_fotofd5bb7dd_upright.png')
