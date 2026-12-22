"""Prova gráfica A4. Mantém recortes vetoriais 1:1 da R02. Não inserir como folha de calibração."""
from io import BytesIO
from pathlib import Path
import os
import json
import numpy as np
import pymupdf as fitz
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT=Path(__file__).resolve().parents[1]
BLUE='#145185'
INK='#192C3B'
TEAL='#04665B'


def rotulos():
    fonts=Path(os.environ.get('CAMP_FONT_DIR','/usr/share/fonts/truetype/liberation'))
    for weight in ['Regular','Bold']:
        pdfmetrics.registerFont(TTFont(weight,str(fonts/('LiberationSans-'+weight+'.ttf'))))
    tmp=BytesIO()
    c=Canvas(tmp,pagesize=(210*mm,297*mm),invariant=1,initialFontName='Regular')
    def text(x,y,s,size=9,bold=False,color=INK):
        c.setFont('Bold' if bold else 'Regular',size)
        c.setFillColor(color)
        c.drawString(x*mm,(297-y)*mm,s)
    text(15,12,'CAMP    /    LABORATÓRIO DE DIGITALIZAÇÃO',8,True,TEAL)
    text(157,12,'HD ULTRA    /    R02    /    A4',8,True,TEAL)
    text(15,20,'Prova de impressão em escala real',18,True)
    text(15,26,'Imprimir a 100% no mesmo papel e com o mesmo perfil da folha grande. Uso exclusivo da gráfica.',9)
    text(15,168,'01     MARCADOR   /   60 × 30 mm',8.4,True,TEAL)
    text(90,168,'02     BRANCO E PRETO   /   Lab D50',8.4,True,TEAL)
    text(90,209,'W     95,4    –0,5     2,3',9,True)
    text(146,209,'B     24,0      0,0    –0,8',9,True)
    text(15,216,'03     TRAMA VERTICAL   /   0,3048 mm',8.4,True,TEAL)
    text(15,239,'04     RÉGUA E DIAGONAIS   /   conferir 100 mm entre as marcas 10 e 20',8.4,True,TEAL)
    text(15,283.5,'Não usar esta página A4 no assistente de calibração.',10.5,True,BLUE)
    text(15,288.25,'Carta IT8 R220702  /  288 campos. Avaliar a cor com espectrofotômetro e a trama com lupa.',8.9)
    c.showPage()
    c.save()
    return tmp.getvalue()


def gerar():
    file,=ROOT.glob('*Full_Calibration*.pdf')
    out=ROOT/'testes'/'CAMP_HD_Ultra_Prova_Grafica_A4_R02.pdf'
    with fitz.open(file) as src, fitz.open(stream=rotulos(),filetype='pdf') as dest:
        dest.set_metadata({'title':'CAMP | HD Ultra R02 | Prova de impressão A4','author':'CAMP'})
        p=dest[0]
        dest.xref_set_key(dest.pdf_catalog(),'ViewerPreferences','<< /PrintScaling /None >>')
        def rect(x,y,w,h):
            return fitz.Rect(x*mm,y*mm,(x+w)*mm,(y+h)*mm)
        pieces=[(33,55,183,130,13.5,30),(954,63,63,31.5,15,171),
                (400,220,48,30,90,172.5),(400,330,48,30,146,172.5),
                (300,420,180,13,15,219),(75,450,180,37,15,242)]
        for x,y,w,h,a,b in pieces:
            p.show_pdf_page(rect(a,b,w,h),src,0,clip=rect(x,y,w,h))
        dest.save(out,garbage=4,deflate=True,no_new_id=True)
    with fitz.open(file) as src,fitz.open(out) as dst:
        p=dst[0]
        assert len(dst)==1 and abs(p.rect.width/mm-210)<.001 and abs(p.rect.height/mm-297)<.001
        assert not p.get_images() and '/None' in dst.xref_get_key(dst.pdf_catalog(),'ViewerPreferences')[1]
        def data(page,x,y,w,h):
            pix=page.get_pixmap(clip=rect(x,y,w,h),dpi=254,alpha=False)
            return np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,3),pix.x,pix.y
        im=data(p,0,0,210,297)[0]
        it,x,y=data(src[0],32,54,185,132)
        loc=[(55+6.5*j,73+6.5*i) for i in range(12) for j in range(22)]+[(48.5+6.5*i,160.75) for i in range(24)]
        for u,v in loc:
            assert np.array_equal(im[int(10*(v-25)),int(10*(u-19.5))],it[int(v*10)-y,int(u*10)-x])
        for u,v,src_y in [(114,187.5,235),(170,187.5,345)]:
            a,xx,yy=data(src[0],423,src_y-1,2,2)
            assert np.array_equal(im[int(v*10),int(u*10)],a[int(src_y*10)-yy,4240-xx])
        j,i=np.mgrid[:20,:40]
        bits=im[((172.5+1.5*(j+.5))*10).astype(int),((16.5+1.5*(i+.5))*10).astype(int)].mean(2)<128
        matrix=np.array([list(map(int,r)) for r in (ROOT/'dados/marcador.txt').read_text().split()])
        assert np.array_equal(bits,matrix)
        def pos(y):
            line=im[round(y*10),:,0]<128
            return np.flatnonzero(np.diff(np.r_[False,line,False])).reshape(-1,2).mean(1)/10
        marks=pos(248.5)
        assert 99.9<=marks[12]-marks[2]<=100.1
        assert len(pos(225))>=589
        assert len(pos(268))>=62
        res={'it8_iguais':len(loc),'modulos':int((bits==matrix).sum()),'WB_iguais':2,
             'regua_mm':round(float(marks[12]-marks[2]),3),'trama':len(pos(225)),'diagonais':len(pos(268)),'ppi':254}
        (out.parent/'prova_a4.json').write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8')
        print(res)


if __name__=='__main__':
    gerar()

