"""Gera a prova vetorial R04 em milímetros. O SVG é uma simulação sRGB."""
import argparse
import csv
import hashlib
import html
import io
import math
import os
from mapas_pdf import fontes
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import re
from pathlib import Path
from urllib.request import urlopen

from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DictionaryObject as Dict, ArrayObject as Arr, FloatObject as F, NameObject as Name

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'dados'
NAME = 'CAMP_HD_Ultra_Full_Calibration_R04'
URL = 'https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/it8files/R220702.it8'
SHA = 'a00812548b8dacc2c76e07f77f16383dcc4398e84ea9640c8de602c35fca9163'
W, H = 1105., 593.
MX, MY = 955.5, 64.5
PX, PY = 51.75, 69.75
WHITE, BLACK = (95.4, -0.5, 2.3), (24., 0., -0.8)
PITCH = 0.3048  # 0,012 polegada


def positions():
    for row in range(12):
        for col in range(22):
            yield chr(row+65)+str(col+1), PX+col*6.5, PY+row*6.5, 6.5, 6.5
    for col in range(24):
        yield 'GS'+str(col), PX-6.5+col*6.5, PY+84.75, 6.5, 13.


def read_it8(data):
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError('O arquivo diverge da tabela R220702 verificada. Preserve os bytes originais.')
    text = data.decode('ascii')
    header = text.split('BEGIN_DATA_FORMAT')[1].split('END_DATA_FORMAT')[0].split()
    rows = text.split('END_DATA_FORMAT')[1].split('BEGIN_DATA')[1].split('END_DATA')[0]
    colors = {}
    for line in rows.strip().splitlines():
        v = dict(zip(header, line.split(), strict=True))
        tag = v['SAMPLE_ID']
        if tag in colors:
            raise ValueError('ID repetido ' + tag)
        colors[tag] = tuple(float(v['LAB_'+k]) for k in 'LAB')
    if set(colors) != {p[0] for p in positions()} or 'R220702 Batch Average' not in text:
        raise ValueError('Confira o lote e as amostras IT8.')
    return colors


def rgb(lab):
    # Lab D50 -> XYZ D50 -> sRGB, com recorte apenas para a prévia.
    L, a, b = lab
    fy = (L+16)/116
    def inv(t):
        return t**3 if t > 6/29 else (t-4/29)*3*(6/29)**2
    x, y, z = .9642*inv(fy+a/500), inv(fy), .8249*inv(fy-b/200)
    def enc(v):
        v = max(0, min(1, v))
        return round(255*(v*12.92 if v <= .0031308 else 1.055*v**(1/2.4)-.055))
    return tuple(map(enc, (3.1338561*x-1.6168667*y-.4906146*z,
                          -.9787684*x+1.9161415*y+.033454*z, .0719453*x-.2289914*y+1.4052427*z)))


def n(x):
    return ('%.5f'%x).rstrip('0').rstrip('.') if x else '0'


def seq(a):
    return ' '.join(n(z) for z in a)


def pdfpath(path):
    return ' '.join('%s %s %s'%(n(x),n(H-y),'m' if i==0 else 'l') for i,(x,y) in enumerate(path))


def svgpath(path):
    return 'M'+' '.join(seq(t) for t in path)


def build(colors):
    bits=(DATA/'marcador.txt').read_text().splitlines()
    assert len(bits)==20 and all(len(z)==40 and set(z)<={'0','1'} for z in bits)
    digest=hashlib.sha256(('\n'.join(bits)+'\n').encode('ascii')).hexdigest()
    if digest!='5437870fe4af506998d02f45644d2fb891e8a080e72e804a9dcbe95cd75cc96c':
        raise ValueError('A matriz da folha 180119 foi alterada. Confira a referência.')
    fonts=Path(os.environ.get('CAMP_FONT_DIR','/usr/share/fonts/truetype/liberation'))
    for family in ('LiberationSans','LiberationMono'):
        pdfmetrics.registerFont(TTFont(family,str(fonts/(family+'-Regular.ttf'))))
    stream=io.BytesIO()
    c=Canvas(stream,pagesize=(mm*W,mm*H),pageCompression=0,invariant=1,initialFontName="LiberationSans")
    c.scale(mm,mm)
    c.setLineCap(0)
    c.setLineJoin(1)
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{n(W)}mm" height="{n(H)}mm" viewBox="0 0 {n(W)} {n(H)}" font-family="Liberation Sans,Arial,sans-serif">',
         '<title>CAMP | HD Ultra i3650s | Prova R04. Prévia sRGB sem validação física.</title>']

    def rect(x,y,w,h,k):
        c.setFillColorCMYK(0,0,0,k)
        c.rect(x,H-y-h,w,h,stroke=0,fill=1)
        color='#'+('%02x'%round(255*(1-k)))*3
        svg.append(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{color}"/>')

    def target(tag,x,y,w,h,lab):
        c.addLiteral('%CAMP_'+tag+'\n/Lab8 cs '+seq(lab)+' scn\n'+seq([x,H-y-h,w,h])+' re f')
        svg.append(f'<rect id="{tag}" x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="#%02x%02x%02x"/>'%rgb(lab))

    def txt(x,y,s,size,center=False,mono=False):
        c.setFillColorCMYK(0,0,0,1)
        c.setFont('LiberationMono' if mono else 'LiberationSans',size)
        (c.drawCentredString if center else c.drawString)(x,H-y,s)
        anc='middle' if center else 'start'
        face=' font-family="monospace"' if mono else ''
        svg.append(f'<text x="{n(x)}" y="{n(y)}" font-size="{n(size)}" text-anchor="{anc}"{face}>{html.escape(s)}</text>')

    def lines(paths,w):
        c.addLiteral('0 0 0 1 K '+n(w)+' w '+' '.join(pdfpath(p) for p in paths)+' S')
        svg.append('<path fill="none" stroke="#000" stroke-linejoin="round" stroke-width="'+n(w)+'" d="'+' '.join(svgpath(p) for p in paths)+'"/>')

    def group(s):
        svg.append('<g id="'+s+'">')

    def end():
        svg.append('</g>')

    group('identificacao')
    txt(12.5,20.7,'CAMP   /   HD Ultra i3650s   /   6779G014   /   Full Calibration   /   R04   /   PROVA SEM VALIDACAO',8.7)
    end()
    group('alvo')
    rect(35.5,56.5,177.5,126.5,.5)
    rect(PX-6.75,PY-6.75,156.5,105,1)
    rect(PX-6.25,PY-6.25,155.5,104,.49)
    for j in range(22):
        for y in [PY-1.4,PY+82.8]:
            txt(PX+(j+.5)*6.5,y,str(j+1),4.25,True)
    for j in range(12):
        for x in [PX-3.25,PX+146.25]:
            txt(x,PY+4.7+6.5*j,chr(65+j),4.25,True)
    for x,dx in [(PX-3.,1),(PX+146.,-1)]:
        for y,dy in [(PY-3.25,1),(PY+81.15,-1)]:
            rect(min(x,x-dx*3.25),y-.125,3.25,.25,0)
            rect(x-.125,min(y,y-dy*3.),.25,3.,0)
    for tag,x,y,w,h in positions():
        target(tag,x,y,w,h,colors[tag])
    # A borda preta termina antes do primeiro pixel útil dos cinzas.
    rect(PX-6.75,PY+84.25,156.5,.5,1)
    for x in (PX-6.75,PX+149.25):
        rect(x,PY+84.75,.5,13.,1)
    rect(PX-.25,PY+84.75,.5,13.,1)
    rect(PX+142.75,PY+84.75,.5,13.,0)
    lines([[(x+dx*2,y),(x,y),(x,y+2)] for y in [55.75] for x,dx in [(34,1),(215,-1)]],.15)
    txt(45,173.75,'IT8.7/2-1993',3.15)
    txt(45,178.5,'2022:07',3.15)
    txt(148,178.75,'Charge: R220702',6.5)
    end()
    group('marcador')
    pp=[]
    sv=[]
    for r,t in enumerate(bits):
        for q in re.finditer('1+',t):
            x,y,w=MX+1.5*q.start(),MY+1.5*r,1.5*len(q.group())
            pp.append(seq((x,H-y-1.5,w,1.5))+' re')
            sv.append(f'M{n(x)} {n(y)}h{n(w)}v1.5h-{n(w)}z')
    c.addLiteral('0 0 0 1 k '+' '.join(pp)+' f')
    svg.append('<path d="'+' '.join(sv)+'"/>')
    txt(MX+30,MY+32.25,'Down',2.8,True,True)
    txt(MX+30,MY+41.,'W: 95.4:-0.5:2.3  B: 24.0:-0.0:-0.8',2.8,True,True)
    txt(MX+30,MY+44.,'Ver 7 R220702 Batch:180119',2.8,True,True)
    end()
    group('campos')
    target('W',0,200.25,W,90,WHITE)
    target('B',0,303.75,W,90,BLACK)
    end()
    group('trama')
    count=math.floor(W/PITCH)
    for first in range(0,count,200):
        lines([[(x,416.5),(x,441.9)] for i in range(first,min(first+200,count))
               for x in [(i+.25)*PITCH]],PITCH/2)
    end()
    group('escala')
    for x in range(0,1101,10):
        txt(x if x else 1.6,454.85,str(x//10),4.25,True)
    for step,length in [(10,5),(1,2)]:
        paths=[[(x,458.3-length/2),(x,458.3+length/2)] for x in range(1,1105)
               if (10 if x%10==0 else 1)==step]
        lines(paths,.25)
    lines([[(0,463.3),(W,463.3)]],.35)
    end()
    group('diagonais')
    paths=[]
    for i in range(-8,393):
        x=i*math.sqrt(8)+2.485
        a,b=max(-1,-x-1),min(21,W+1-x)
        if a<b:
            paths.append([(x+a,465.8+a),(x+b,465.8+b)])
    # Recorte retangular, para manter a altura integral na extremidade do traço inclinado.
    c.addLiteral('q '+seq([0,H-485.8,W,20])+' re W n')
    svg.append('<defs><clipPath id="banda"><rect x="0" y="465.8" width="1105" height="20"/></clipPath></defs><g clip-path="url(#banda)">')
    lines(paths,.25)
    c.addLiteral('Q')
    end()
    end()
    group('zigue-zague')
    t=496.75
    lines([[(i*5,t),(i*5,t+25.4)] for i in range(1,221)],.25)
    paths=[]
    # Eixo do primeiro vértice teórico, medido em relação ao início das barras.
    y0=t+.14
    for i in range(221):
        x=i*5
        if i%2==0:
            path=[(x+(.45 if j%2==0 else 4.55),y0+j*4.10) for j in range(7)]
        else:
            path=[(x+2.5,y0)]+[(x+(.45 if j%2==0 else 4.55),y0+(j+.5)*4.10) for j in range(6)]+[(x+2.5,y0+24.6)]
        paths.append(path)
    lines(paths,.18)
    end()
    c.showPage()
    c.save()
    wr=PdfWriter()
    page=wr.add_page(PdfReader(io.BytesIO(stream.getvalue())).pages[0])
    wr.pdf_header='%PDF-1.5'
    wr.add_metadata({'/Title':'CAMP | HD Ultra i3650s | Full Calibration R04 | Prova experimental','/Author':'CAMP'})
    wr.root_object[Name('/ViewerPreferences')]=Dict({Name('/PrintScaling'):Name('/None')})
    page['/Resources'][Name('/ColorSpace')]=Dict({Name('/Lab8'):Arr([Name('/Lab'),Dict({Name('/WhitePoint'):Arr([F(.9642),F(1),F(.8249)]),Name('/Range'):Arr([F(-128),F(127),F(-128),F(127)])})])})
    fontes(wr)
    pdf=io.BytesIO()
    wr.write(pdf)
    data=pdf.getvalue()
    assert data.count(b'%CAMP_')==290
    (ROOT/(NAME+'.pdf')).write_bytes(data)
    (ROOT/(NAME+'.svg')).write_text('\n'.join(svg+['</svg>']),encoding='utf8')
    with (DATA/'posicoes.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['ID','centro_x_mm','centro_y_mm','largura_mm','altura_mm'])
        for tag,x,y,w,h in positions():
            out.writerow([tag,n(x+w/2),n(y+h/2),n(w),n(h)])


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    g=cli.add_mutually_exclusive_group(required=True)
    g.add_argument('it8',nargs='?',type=Path,help='Caminho para o R220702.it8 da Contex')
    g.add_argument('--baixar',action='store_true',help='Obter a tabela de referência da Contex em memória')
    args=cli.parse_args()
    if args.baixar:
        with urlopen(URL,timeout=30) as response:
            raw=response.read(100000)
    else:
        raw=args.it8.read_bytes()
    build(read_it8(raw))
