"""Impõe a mesma frente Lab a 100% em 609,6 x 1.145 mm com marcas externas.
A orientação neste arquivo diz respeito exclusivamente à impressão e ao corte.
"""
from pathlib import Path
import json, math, csv
import numpy as np
import pymupdf as fitz
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject, DictionaryObject, DecodedStreamObject, RectangleObject

ROOT=Path(__file__).resolve().parents[1]
M=72/25.4
def fmt(x):
    return ('%.9f'%x).rstrip('0').rstrip('.')

def produzir(entrada,saida):
    w=PdfWriter()
    p=w.add_page(PdfReader(entrada).pages[0])
    assert p.rotation==0 and max(abs(float(p.mediabox.width)/M-1105),abs(float(p.mediabox.height)/M-593))<.001
    conteudo=p.get_contents().get_data()
    # PDF em pontos, origem inferior esquerda. O conteúdo interno não é rasterizado.
    prefix=f'q 0 1 -1 0 {fmt(601.3*M)} {fmt(20*M)} cm\n'.encode()
    cmd=['Q','q',f'{fmt(M)} 0 0 {fmt(M)} 0 0 cm','0 0 0 1 K 0 0 0 1 k 0 J 0 j']
    def linha(x,y,u,v,esp=.15):
        cmd.append(f'{esp} w {fmt(x)} {fmt(y)} m {fmt(u)} {fmt(v)} l S')
    def texto(x,y,t,h=3):
        assert t.isascii() and '(' not in t and ')' not in t
        cmd.append(f'BT /F1+0 {h} Tf 1 0 0 1 {x} {y} Tm ({t}) Tj ET')
    assert '/F1+0' in p['/Resources']['/Font']
    for x,s in [(8.3,-1),(601.3,1)]:
        for y,d in [(20,-1),(1125,1)]:
            linha(x+s*.8,y,x+s*2.9,y)
            linha(x,y+d*3,x,y+d*9)
        # Eixos longos à esquerda e à direita, no descarte.
        u=x+s*1.85
        linha(u,72.5,u,1072.5,.09)
        for y in (72.5,1072.5):
            linha(x+s*.7,y,x+s*2.9,y,.16)
    for v in (14,1131):
        linha(54.8,v,554.8,v,.10)
        for x in [54.8,554.8]:
            linha(x,v-2,x,v+2,.16)
    texto(54.8,1134.6,'CAMP   /   HD ULTRA i3650s   /   R04      +      PROVA    1:1      /      SEM AJUSTE AUTOMATICO')
    texto(480,1134.6,'REFERENCIA TRANSVERSAL     500 mm')
    texto(54.8,8.3,'CORTE FINAL     593 x 1105 mm     /     REMOVER AS QUATRO MARGENS')
    texto(465,8.3,'REFERENCIAS LATERAIS     1000 mm     /     100%')
    # Prolongamento de 2 mm exclusivamente nas pontas de W e B.
    for x,lab in [(208.55,'95.4 -0.5 2.3'),(312.05,'24 0 -0.8')]:
        for y in [18,1125]:
            cmd.append(f'/Lab8 cs {lab} scn {x} {y} 90 2 re f')
    cmd.append('Q')
    cs=DecodedStreamObject()
    cs.set_data(prefix+conteudo+b'\n'+('\n'.join(cmd)+'\n').encode())
    p.replace_contents(cs)
    def ret(*a):return RectangleObject([v*M for v in a])
    p.mediabox=ret(0,0,609.6,1145)
    p.cropbox=ret(0,0,609.6,1145)
    p.trimbox=ret(8.3,20,601.3,1125)
    p.bleedbox=ret(8.3,18,601.3,1127)
    w.root_object[NameObject('/ViewerPreferences')]=DictionaryObject({NameObject('/PrintScaling'):NameObject('/None')})
    w.add_metadata({'/Author':'CAMP','/Title':'CAMP | HD Ultra | R04 | Plotter 24 pol | 100%'})
    w.pdf_header='%PDF-1.5'
    with saida.open('wb') as f:
        w.write(f)

def testar(entrada,saida):
    with fitz.open(entrada) as a,fitz.open(saida) as b:
        p,q=a[0],b[0]
        assert len(b)==1 and not q.get_images() and p.read_contents() in q.read_contents()
        assert 'CORTE FINAL' in q.get_text()
        assert np.allclose(np.array(q.rect)/M,[0,0,609.6,1145],atol=.0001)
        assert np.allclose(np.array(q.trimbox)/M,[8.3,20,601.3,1125],atol=.0001)
        assert '/None' in b.xref_get_key(b.pdf_catalog(),'ViewerPreferences')[1]
        with (ROOT/'dados/posicoes.csv').open() as f:
            pos=np.array([r[1:3] for r in list(csv.reader(f))[1:]],float)
        xy=np.vstack([pos,[552.5,245.25],[552.5,348.75]])
        i,j=np.mgrid[0:20,0:40]
        bits=np.column_stack([955.5+(j.ravel()+.5)*1.5,64.5+(i.ravel()+.5)*1.5])
        ref=np.array([int(c) for c in ''.join((ROOT/'dados/marcador.txt').read_text().split())])
        for dpi in [127,254]:
            s=dpi/25.4
            def pontos(page,pts):
                pix=page.get_pixmap(dpi=dpi)
                im=np.frombuffer(pix.samples_mv,'u1').reshape(pix.height,pix.width,3)
                x,y=(pts*s).astype(int).T
                return im[y,x].copy()
            girar=lambda r:np.column_stack([8.3+r[:,1],1125-r[:,0]])
            orig=pontos(p,xy)
            copia=pontos(q,girar(np.vstack([xy,bits])))
            assert np.array_equal(copia[:290],orig)
            assert np.array_equal(copia[290:].mean(1)<128,ref)
        def comprimento(x0,y0,x1,y1,vertical):
            pix=q.get_pixmap(clip=fitz.Rect(x0*M,y0*M,x1*M,y1*M),dpi=508,colorspace=fitz.csGRAY)
            v=(np.frombuffer(pix.samples_mv,'u1').reshape(pix.height,pix.width)<125).sum(1 if vertical else 0)
            runs=np.flatnonzero(np.diff(np.r_[False,v>20,False])).reshape(-1,2)
            assert len(runs)==2
            return round(float(np.diff(runs.mean(1))[0]/20),5)
        maior=[comprimento(x,60,x+3.1,1085,True) for x in (5.3,601.2)]
        menor=[comprimento(42,y,563,y+5,False) for y in (11.5,1128.5)]
        assert max(abs(v-1000) for v in maior)<.06 and max(abs(v-500) for v in menor)<.06
        return dict(pagina_mm=[609.6,1145],corte_mm=[593,1105],rotacao_graus=90,
                    miolo_identico=True,ppi_centros=[127,254],cores_e_faixas=290,modulos=800,
                    ppi_controle=508,longitudinais_mm=maior,transversais_mm=menor)

if __name__=='__main__':
    src,=ROOT.glob('*Full_Calibration*.pdf')
    dst=ROOT/'inspecao/CAMP_HD_Ultra_Plotter_24_R04.pdf'
    produzir(src,dst)
    r=testar(src,dst)
    (dst.parent/'plotter.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
    print(r)
