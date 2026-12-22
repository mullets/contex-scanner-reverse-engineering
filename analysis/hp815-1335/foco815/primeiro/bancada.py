"""Teste 27 do SCANtest 02885 com as folhas numeradas e o estado das duas projeções."""
import csv,hashlib,json,os,sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
os.chdir(here.parent)
sys.path.insert(0,str(here.parent/'re27'))
assert os.environ.get('EDICAO','02885')=='02885'
from par import Par,registrar,np,line
import optica
sys.path.insert(0,str(here.parent))
import vetorial
r03=here.parent/'kit'/'815-01-R03.pdf'
r01=here.parent/'kit'/'815-02-R01.pdf'
# Os PDFs antigos são verificados na importação da bancada de referência.
# A projeção deste ensaio usa exclusivamente as duas folhas numeradas.
optica.pdf=r03
def sha(file):return hashlib.sha256(file.read_bytes()).hexdigest()
def check():
    import fitz
    lod={}
    for p in (r03,r01):
        with fitz.open(p) as f:
            assert f.page_count==1
            w,h=[round(t*25.4/72,3) for t in (f[0].rect.width,f[0].rect.height)]
            assert (w,h)==((1100,120) if p==r03 else (1066.8,240)),(p,w,h)
            lod[p.name]=dict(sha256=sha(p),mm=[w,h])
    return lod

def norm(pair):
    return [[round(float(v),9) for v in camera] for camera in pair]

class Numerada(Par):
    def capture(self):
        self.record()
        al=vetorial.cor(self.pair) if self.troca else line(self.pair,r03)
        if self.branca:al[:]=195
        return al
    def focus(self):
        self.record()
        return vetorial.cor(self.pair)

def etapa(n,pair,cam,modo,habilita):
    antes=norm(pair)
    ben=Numerada(pair,cam,habilita)
    ben.troca=n=='troca'
    ben.branca=n=='branco'
    imagem=ben.capture()
    guia=np.full_like(imagem,195)
    foco=ben.focus()
    pads={14:guia,40:guia,15:foco,42:foco,43:foco,44:foco,45:foco}
    r=registrar(n,cam,imagem,ben,habilita,pads,False)
    assert r['sha']=='2f9e734e07d9e7e021f2031c507e854494421bc58134e13741ccfb93044cd057'
    assert r['exe']=='dac5f2ff1a55f6d0599c6aecf187ac870e80b9e4c617717ef6dabd582c6e16b7'
    assert r['checks'] and all(z[0]==0 and z[4]-z[5]==400 for z in r['checks'])
    assert antes[1-cam]==norm(pair)[1-cam]
    if not habilita:assert antes==norm(pair)
    codigos=sorted({int(z[12+cam]) for z in r['branch'] if z[4]=='0x1000f744'})
    verdict=[z[3] for z in r['logs'] if z[0]=='verdict']
    valores=[z[2] for z in r['logs'] if z[:2]==['target',48]]
    canais=Counter(z[1] for z in r['signals'])
    ok=(r['steps'][-1]==54 and codigos==[3] and verdict==['0x18a6','0x18a6'])
    h=hashlib.sha256(json.dumps(r['signals'],separators=(',',':')).encode()).hexdigest()
    linha=[n,modo,'AB'[cam],int(habilita),int(ok),r['steps'][-1],'/'.join(map(str,codigos)),*(verdict or ['','']),
           sum(z[0]=='ajuste' for z in r['logs']),valores[0] if valores else '',valores[-1] if valores else '',
           sum(canais[t] for t in (14,40)),sum(canais[t] for t in (15,42,43,44,45)),len(r['signals']),
           ' '.join(map(str,r['steps'])),json.dumps(antes),json.dumps(norm(pair)),json.dumps(canais),h]
    return ok,linha

def direto(caso):
    n,b=caso
    sinais={'pp':[1,1],'pn':[1,-1],'np':[-1,1],'nn':[-1,-1]}
    pair=[[d*.30,d*.50,d*.60,1,b] for d in sinais.get(n,[0,0])]
    inicial=norm(pair)
    registros=[]
    for modo in ['ajuste','releitura']:
        for cam in [0,1]:
            ok,row=etapa(n,pair,cam,modo,modo=='ajuste' and n not in ['travado','troca','branco'])
            registros.append(row)
            if modo=='ajuste' and cam==0 and row[5:9]==[54,'3','0x18a6','0x18a7']:
                continue
            if not ok:break
        if not ok:break
    return n,{'inicial':inicial,'final':norm(pair),'ok':bool(ok)},registros

def lote(arq,lista,pool):
    dados=list(pool.map(direto,lista))
    with (here/f'{arq}.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('caso modo selecao movimentos ok ultima codigo46 A B passos_zoom erro_inicial48 erro_final48 guia foco leituras etapas antes depois por_etapa sha256_sinais'.split())
        for _,_,linhas in dados:w.writerows(linhas)
    (here/f'{arq}.json').write_text(json.dumps({n:d for n,d,_ in dados},indent=2)+'\n')

if __name__=='__main__':
    base=check()
    (here/'insumos.json').write_text(json.dumps(base,indent=2)+'\n')
    with ProcessPoolExecutor(4) as pool:
        for b in (.05,.10,.12):
            lote('direto%03d'%round(b*1000),[(n,b) for n in ['pp','pn','np','nn']],pool)
        lote('controles',[(n,.05) for n in ['nominal','travado','troca','branco']],pool)
    assert base==check()
