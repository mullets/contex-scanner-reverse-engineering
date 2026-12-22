"""Auditoria de AB com a DLL original intacta e o estado pós-27."""
from pathlib import Path
import csv,hashlib,json,os,sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
import fitz
from scipy.ndimage import gaussian_filter1d
import continuo as c

if not __debug__: raise RuntimeError('As asserções precisam estar ativas')
DIR=Path(__file__).resolve().parent
KIT9=DIR.parent/'kit9'
sys.dont_write_bytecode=True
sys.path.insert(0,str(KIT9))
os.chdir(KIT9)
import medir_M01 as m
import original as hp
dados=json.loads((DIR.parent/'replica'/'direto100.json').read_text())
GEO=dados['pp']['final']
with Path('baseline.csv').open() as f:
    kit={r['caso']:r for r in csv.DictReader(f) if (r['serie'],r['fase'],r['cenario'])==('100','final','diagnostico')}

@lru_cache(16)
def raster(dpi,phase,escala):
    """Altera a fase da grade, desfaz a translação na leitura e conserva a posição física."""
    with fitz.open(c.R01) as doc:
        p=doc[0]
        y=p.rect.height*.5
        clip=fitz.Rect(0,y-.4,p.rect.width,y+.4)
        a=dpi/72
        mat=fitz.Matrix(a*escala,0,0,a,p.rect.width*.5*a*(1-escala)-phase,0)
        z=p.get_pixmap(matrix=mat,colorspace=fitz.csGRAY,clip=clip)
        row=np.frombuffer(z.samples,'u1').reshape(z.height,-1)[z.height//2]
        xx=(np.arange(z.width)+z.x+.5+phase)*25.4/dpi-533.4
        return xx,row.astype(float)/255

@lru_cache(32)
def amostras(modo,dpi,phase,escala,sigma):
    if modo=='MuPDF':
        xx,row=raster(dpi,phase,escala)
    elif modo=='area':
        q=25.4/dpi
        xx=(np.arange(42*dpi)+.5+phase)*q-533.4
        pitch=.3*escala*c.M
        def area(w):
            ciclos=np.clip(w/pitch+1740,0,3480)
            return pitch*(np.floor(ciclos)/2+np.minimum(ciclos%1,.5))
        row=1-(area(xx+q/2)-area(xx-q/2))/q
    else: raise ValueError(modo)
    return xx,gaussian_filter1d(row,sigma*dpi/25.4)

def construir(g,modo,dpi,phase,escala,delta):
    if modo=='CDF':return c.linha(g,delta,escala)
    canais=[]
    for i,vetor in enumerate(g):
        x,y=c.xy(i,vetor)
        assert abs(y).max()+9*vetor[4]<25
        h=np.interp(x-delta,*amostras(modo,dpi,phase,escala,vetor[4]))
        canais.append(np.rint(45+150*h).astype('u1'))
    t=np.concatenate(canais)
    t[:676]=0
    t[9714:11646]=0
    t[20684:]=0
    return t

def medir(job):
    grupo,caso,sigma,modo,dpi,phase,escala,delta=job
    g=[v.copy() for v in dados[caso]['final']]
    g[0][4]=sigma
    t=construir(g,modo,dpi,phase,escala,delta)
    ret,bordas,avisos=hp.focus(t,True)
    hp.verify()
    assert ret and len(avisos)==3
    msg={k:(v,s) for k,v,s in avisos}
    ca,cb=[hp.get(hp.o+off) for off in (0x40,0x58)]
    a,b,ab=[msg[k][0] for k in ('A','B','AB')]
    assert abs(min(ca,cb)/max(ca,cb)-ab)<1e-10
    ok=[int(msg[k][1]=='OK') for k in ('A','B','AB')]
    assert ok==[int(v>=lim-.005) for v,lim in zip((a,b,ab),(.70,.70,.80))]
    if grupo=='nominal' and modo=='MuPDF' and dpi==1200:
        assert np.array_equal(t,m.linha(g,m.R01,'diagnostico'))
        if g==dados[caso]['final']: assert hashlib.sha256(t.tobytes()).hexdigest()==kit[caso]['sha256_9']
    return [grupo,caso,sigma,modo,dpi,phase,escala,delta,ca,cb,*[round(v,8) for v in (a,b,ab)],*ok]

def cenarios():
    for caso in ['pp','pn','np','nn']:
        for sigma in ([.06,.05] if caso in ('pp','pn') else [.05]):
            for modo,dpi in [('MuPDF',1200),('area',1200),('MuPDF',4800),('area',9600),('CDF',0)]:
                yield ['nominal',caso,sigma,modo,dpi,0,1,0]
    for sigma in (.06,.05):
        for modo,dpi in [('MuPDF',1200),('CDF',0)]:
            for um in range(-30,31): yield ['posicao','pp',sigma,modo,dpi,0,1,um/1000]
            for ppm in range(-1000,1001,100): yield ['escala','pp',sigma,modo,dpi,0,1+ppm/1e6,0]
        for modo,dpi in [('MuPDF',1200),('area',1200),('MuPDF',4800),('area',9600)]:
            for q in range(16):yield ['fase','pp',sigma,modo,dpi,q/16,1,0]
        for ppm in (-1000,-500,0,500,1000):
            for um in range(-30,31,5):yield ['combinado','pp',sigma,'CDF',0,0,1+ppm/1e6,um/1000]
    for sigma in (.05,.055,.057,.058,.059,.06,.061):
        for um in range(-30,31,5):yield ['margem','pp',sigma,'CDF',0,0,1,um/1000]

if __name__=='__main__':
    from itertools import groupby
    assert c.validar()
    headers='grupo caso sigma_A metodo ppi fase_px escala desloc_mm ultimo_A primeiro_B foco_A foco_B AB ok_A ok_B ok_AB'.split()
    with ProcessPoolExecutor(4) as pool,(DIR/'leituras.csv').open('w',newline='') as saida:
        w=csv.writer(saida,lineterminator='\n')
        w.writerow(headers)
        resultados=[]
        for row in pool.map(medir,cenarios(),chunksize=8):
            w.writerow(row)
            resultados.append(row)
    with (DIR/'resumo.csv').open('w',newline='') as saida:
        w=csv.writer(saida,lineterminator='\n')
        w.writerow('grupo caso sigma_A metodo ppi n menor_A menor_B menor_AB maior_AB ok_A ok_B ok_AB'.split())
        for chave,linhas in groupby(resultados,key=lambda r:r[:5]):
            grupo=list(linhas)
            z=[*chave,len(grupo),*[min(row[j] for row in grupo) for j in [10,11,12]],max(row[12] for row in grupo),*[sum(row[j] for row in grupo) for j in [13,14,15]]]
            w.writerow(z)
            print(*z)
