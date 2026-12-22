"""Localiza as formas nos dois PDFs e converte as coordenadas para o scanner."""
from pathlib import Path
from hashlib import sha256
import csv,fitz
here=Path(__file__).resolve().parent
def medir():
    for nome,pol in [('815-03-R24.pdf',42),('815-04-R25.pdf',40)]:
        path=here.parent/'kit'/nome
        h=sha256(path.read_bytes()).hexdigest()
        assert h=={42:'7e354c5a083eefe49140a3592721c7f89015b4b2be09ba483a15b602de9b154d',40:'d9b5b8085b1d825b9ee18ef2f29c0e79b60133bdc1e76444c956706181a6c422'}[pol]
        with fitz.open(path) as doc:
            p=doc[0]
            assert len(doc)==1 and abs(p.rect.width/72-pol)<1e-5
            assert abs(p.rect.height*25.4/72-600)<.001
            figuras=p.get_drawings()
            (marcador,)=[a for a in figuras if len(a['items'])==204]
            (it8,)=[a for a in figuras if abs(a['rect'].width*25.4/72-180)<.001 and abs(a['rect'].height*25.4/72-105.6)<.001]
            margem=(42-pol)*25.4/2
            for alvo,a,pedido in [('marcador',marcador,34.),('moldura_IT8',it8,3.3)]:
                x0,y0,x1,y1=[v*25.4/72 for v in a['rect']]
                yield [nome,h,pol,alvo,*[round(v,3) for v in (margem,x0,y0,x1,y1,x0+margem,x1+margem,pedido*25.4-margem)]]
if __name__=='__main__':
    with (here/'posicoes.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('arquivo sha256 largura_pol alvo margem_mm X0_pdf Y0_pdf X1_pdf Y1_pdf X0_scanner X1_scanner pedido_X_pdf'.split())
        w.writerows(medir())
