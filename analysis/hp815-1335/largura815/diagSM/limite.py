"""Teste geométrico da faixa que fica fora do papel no pedido do marcador."""
from janela import *
from integrar import Assistente,identificar
from scipy.ndimage import affine_transform,gaussian_filter
import fitz,numpy as np

def render(path,w,externo):
    assert sha256(path.read_bytes()).hexdigest()=={42:'7e354c5a083eefe49140a3592721c7f89015b4b2be09ba483a15b602de9b154d',40:'d9b5b8085b1d825b9ee18ef2f29c0e79b60133bdc1e76444c956706181a6c422'}[w]
    with fitz.open(path) as doc:
        origem=34-(42-w)/2
        clip=fitz.Rect(origem*72,0,(origem+8)*72,8*72)
        p=doc[0].get_pixmap(dpi=200,clip=clip,colorspace=fitz.csGRAY)
        a=np.full((1600,1600),externo,dtype='u1')
        a[:,:p.width]=np.frombuffer(p.samples,'u1').reshape(1600,p.width)
        return a,p.width
def testes():
    pag=paginas.pagina(38,0)[0][0xc1]
    for w,nome in [(42,'815-03-R24.pdf'),(40,'815-04-R25.pdf')]:
        for externo in ([255] if w==42 else [255,195,128,0]):
            raw,util=render(base/'kit'/nome,w,externo)
            for tipo in ('direto','linear','oculto'):
                if tipo=='oculto' and externo!=255:continue
                luz=raw.astype('f8')/255
                if tipo=='linear':luz=np.where(luz<=.04045,luz/12.92,((luz+.055)/1.055)**2.4)
                if tipo=='oculto':luz[490:780,540:1090]=1
                luz=gaussian_filter(luz,.05*200/25.4)
                im=affine_transform(luz,np.eye(2),offset=(1/6,0),order=1,mode='nearest')
                tag=np.rint(255*im).astype('u1')
                s=Assistente();s.abrir()
                s.write(s.r(s.dev+0x1c8),pag)
                r=identificar(s,tag)
                yield [w,util,externo,tipo,int(r['ok']),r['classe'],r['versao'],r['IT8'],r['limiar'],sha256(tag.tobytes()).hexdigest()]
if __name__=='__main__':
    gravar('limite.csv','papel colunas_papel externo curva identificado classe versao IT8 limiar sha256_imagem',testes())
