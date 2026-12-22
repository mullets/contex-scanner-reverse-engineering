"""Compara PDF e imagem sem chamar os binários de serviço."""
import csv,hashlib,json,sys,re
from pathlib import Path
from collections import Counter
import fitz
import numpy as np
sys.dont_write_bytecode=True
if not __debug__:raise RuntimeError('Ative os asserts do Python.')
local=Path(__file__).resolve().parent
raiz=local.parent
sys.path.insert(0,str(raiz/'kit11'))
from recorte import raster
sha=lambda b:hashlib.sha256(b).hexdigest()
mm=25.4/72
def salvar(nome,data):
    with (local/nome).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
def folhas():
    for nome in ('815-01-R03','815-02-R01','815-03-R24'):
        yield nome,raiz/'kit'/(nome+'.pdf'),raiz/'en'/(nome+'_EN.pdf')
def trilhas():
    for via,pasta in [('principal',raiz/'r42'),('releitura',raiz/'r42/releitura')]:
        for serie,suf in [('050',''),('100','direto100')]:
            f=pasta/'kit11'/('trilha'+suf+'.json')
            for caso,obj in json.loads(f.read_text()).items():
                for fase,quadros in obj['424'].items():
                    for ordem,reg in enumerate(quadros):
                        yield via,serie,caso,fase,ordem,reg

def perfil(doc):
    modo,valor=doc.xref_get_key(doc[0].xref,'Resources/ColorSpace/CorIT8')
    if modo=='null':return ''
    n=int(re.fullmatch(r'\[/ICCBased (\d+) 0 R\]',valor)[1])
    return sha(doc.xref_stream(n))

def analisar(nome,pt,en):
    with fitz.open(pt) as a,fitz.open(en) as b:
        p,q=a[0],b[0]
        assert len(a)==len(b)==1 and p.rect==q.rect and p.mediabox==q.mediabox and p.cropbox==q.cropbox
        assert p.rotation==q.rotation==0 and not p.get_images() and not q.get_images()
        d=p.get_drawings();assert d==q.get_drawings()
        # Fluxos simples dos três mestres, sem XObjects de imagem ou texto aninhado.
        remover=lambda page:re.sub(rb'(?<!\S)BT.*? ET(?!\S)',b'',page.read_contents(),flags=re.S)
        assert remover(p)==remover(q) and p.read_contents()!=q.read_contents()
        textos=lambda page:[s for t in page.get_text('dict')['blocks'] for l in t['lines'] for s in l['spans']]
        st,su=textos(p),textos(q)
        assert len(st)==len(su)
        nums=lambda ss:[(v['text'],v['bbox']) for v in ss if v['text'].isdecimal()]
        assert nums(st)==nums(su)
        assert perfil(a)==perfil(b)
        if nome.endswith('R24'):assert perfil(a)=='2a92d4bae450b76d8b0aa42193df974d75f62738ecebf74f01c5e75b12a95796'
        if nome.endswith('R01'):
            for page in (p,q):
                xx=np.array([float(x) for x in re.findall(rb'([-0-9.]+) 94 \.15 52 re',page.read_contents())])
                assert len(xx)==3480 and np.max(abs(xx-np.arange(-1740,1740)*.3))<1e-8
        return dict(folha=nome,pt=sha(pt.read_bytes()),en=sha(en.read_bytes()),largura_mm=round(p.rect.width*mm,3),altura_mm=round(p.rect.height*mm,3),desenhos=len(d),numeros_fixos=len(nums(st)),legendas_alteradas=sum(x['text']!=y['text'] for x,y in zip(st,su)),sem_texto=sha(remover(q)),icc=perfil(b))
def blocos(nome,pt,en):
    with fitz.open(pt) as a,fitz.open(en) as b:
        if not nome.endswith('R24'):
            # Faixa inteira do alvo e além dos desvios das câmeras.
            def faixa(doc):
                p=doc[0];y=p.rect.height/2
                z=p.get_pixmap(dpi=1200,colorspace=fitz.csGRAY,clip=fitz.Rect(0,y-10/mm,p.rect.width,y+10/mm))
                return np.frombuffer(z.samples,'u1').reshape(z.height,-1)
            u,v=faixa(a),faixa(b)
            assert np.array_equal(u,v)
            yield dict(folha=nome,janela='centro±10mm',ppi=1200,largura_px=u.shape[1],altura_px=u.shape[0],usos=0,diferencas=0,sha_pt=sha(u),sha_en=sha(v))
            return
        contador=Counter((r[0],r[5]) for *_,r in trilhas())
        for sec in (0,1):
            for k in range(10):
                y=(23400 if sec else 5040)+k
                h=2.5 if sec else 4
                u,v=(raster(doc,424,y/1200,h) for doc in [a,b])
                assert np.array_equal(u,v)
                yield dict(folha=nome,janela=y,ppi=424,largura_px=u.shape[1],altura_px=u.shape[0],usos=contador.pop((sec,y),0),diferencas=0,sha_pt=sha(u),sha_en=sha(v))
        assert not contador
        for rot,d,x,y,w,h in [('marcador',200,34,0,8,16),('IT8',424,3.3,1,8,7)]:
            def render(doc):
                z=doc[0].get_pixmap(dpi=d,colorspace=fitz.csGRAY if rot=='marcador' else fitz.csRGB,clip=fitz.Rect(x*72,y*72,(x+w)*72,(y+h)*72))
                return np.frombuffer(z.samples,'u1').reshape(z.height,z.width,z.n)
            u,v=render(a),render(b)
            count=np.count_nonzero((u!=v).any(axis=2))
            yield dict(folha=nome,janela=rot,ppi=d,largura_px=u.shape[1],altura_px=u.shape[0],usos=0,diferencas=count,sha_pt=sha(u),sha_en=sha(v))
if __name__=='__main__':
    geometria=[analisar(*t) for t in folhas()];salvar('geometria.csv',geometria)
    rasters=[b for t in folhas() for b in blocos(*t)];salvar('rasters.csv',rasters)
    print(len(geometria),'pares',sum(x['usos'] for x in rasters),'posições de trilha')
