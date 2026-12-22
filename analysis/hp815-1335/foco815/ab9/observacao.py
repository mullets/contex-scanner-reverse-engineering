"""Instrumentação passiva do teste 9 e comparação com uma segunda implementação."""
from pathlib import Path
from copy import deepcopy
import sys,os,csv,json,hashlib,struct
if not __debug__: raise RuntimeError('Executar com asserções ativas')
base=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
os.chdir(base.parent/'kit9')
sys.path.insert(0,str(Path.cwd()))
import original as x
import medir_M01 as m
import numpy as np

def sha(b):return hashlib.sha256(b).hexdigest()
amostras=[]
blocos=[]
def observar(u,pc,n,d):
    sp=u.reg_read(x.UC_X86_REG_ESP)
    cam=x.get(sp+0x30)
    if pc==0x11058fca:
        # Dois conjuntos de 30 extremos ainda intactos, antes de oito reduções.
        cols=[struct.unpack('<30I',u.mem_read(sp+i,120)) for i in (0x48,0x688)]
        amostras.append((cam,*cols))
    else:
        # A DLL acabou de calcular o contraste. O registrador é um inteiro com sinal.
        c=struct.unpack('<i',struct.pack('<I',u.reg_read(x.UC_X86_REG_ESI)))[0]
        blocos.append((cam,x.get(sp+0x2c),u.reg_read(x.UC_X86_REG_EBX),x.get(sp+0x40),x.get(sp+0x44),c))

def reproduzir(t,edges):
    # O resultado do detector de limites é a entrada desta implementação independente.
    for cam in [0,1]:
        ini,fim=edges[2*cam:2*cam+2]
        inicio=ini+30
        picos=[];vales=[]
        for i in range(inicio,fim-30):
            if len(picos)==len(vales)==30:
                alto=sorted(picos,reverse=True)[7]
                baixos=sorted(v for v in vales if v)
                baixo=baixos[7] if len(baixos)>=8 else 0
                yield (cam,inicio,i,alto,baixo,alto-baixo),(cam,tuple(picos),tuple(vales))
                inicio=i
                picos=[];vales=[]
                continue
            a,v,b=t[i-1:i+2]
            if a<=v>=b and len(picos)<30:picos.append(int(v))
            if a>=v<=b and len(vales)<30:vales.append(int(v))

def janela(j,cam):
    _,ini,fim,pico,vale,c=j
    # O índice anterior à primeira análise é o limite gravado pela DLL.
    return dict(zip([cam+'_'+k for k in ['de','ate_excl','pico8','vale8','contraste']],[ini+1,fim,pico,vale,c]))

def rodar(t,init=True):
    blocos.clear();amostras.clear()
    hist=lambda:struct.unpack('<10d',x.u.mem_read(x.o+0x1d8,80))
    previo=hist() if not init else None
    ret,edges,avisos=x.focus(t,init)
    x.verify()
    tab=hist()
    if not ret:
        assert not avisos and not init and tab==previo
        return {'status':'sem_medida','AB_acumulado':x.get(x.o+0x2c8,'d')}
    assert x.get(x.o+0x310)==30 and x.get(x.o+0x314)==8
    assert x.get(x.o+0x2e8,'d')==.8 and x.get(0x11074d20,'d')==.005
    z=list(reproduzir(t,edges))
    assert len(z)==len(blocos)==len(amostras)
    for i,(bloco,extremos) in enumerate(z):
        assert extremos==amostras[i],(i,extremos,amostras[i])
        assert bloco==blocos[i],(i,bloco,blocos[i])
    validos=[[v for v in blocos if v[0]==cam and v[-1]>1] for cam in [0,1]]
    a,b=validos[0][-1],validos[1][0]
    assert [x.get(x.o+i) for i in (0x40,0x58)]==[a[-1],b[-1]]
    novo=min(a[-1],b[-1])/max(a[-1],b[-1])
    assert tab==((novo,)*10 if init else previo[1:]+(novo,))
    # 0x110593AD guarda a soma em precisão dupla depois de cada adição.
    soma=0.0
    for valor in tab:soma+=valor
    media=soma*.1
    dados={k:(val,msg) for k,val,msg in avisos}
    assert dados['AB'][0]==media==x.get(x.o+0x2c8,'d')
    return dict(**janela(a,'A'),**janela(b,'B'),blocos=len(blocos),validos_A=len(validos[0]),validos_B=len(validos[1]),
                foco_A=dados['A'][0],foco_B=dados['B'][0],AB_bruto=novo,AB_acumulado=media,status=dados['AB'][1],status_A=dados['A'][1],status_B=dados['B'][1],sha256=sha(t.tobytes()))

def linha(g,sigma,tilt):
    g=deepcopy(g)
    g[0][4]=sigma;g[0][2]=tilt
    return m.linha(g,m.R01,'diagnostico')

def sintetico(a,b):
    t=np.zeros(21360,dtype='u1')
    for i,j,c in [(676,9714,a),(11646,20684,b)]:t[i:j]=50+np.arange(j-i)%2*c
    return t

def salvar(nome,lista):
    with (base/nome).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(lista[0]),lineterminator='\n')
        w.writeheader();w.writerows(lista)

def principal():
    ins=json.loads(Path('entradas.json').read_text())
    src=Path('../replica/direto100.json')
    for arq in (src,x.dll,m.KIT/m.R01):assert sha(arq.read_bytes())==ins[arq.name]
    for p in (0x11058fca,0x110590ac):x.u.hook_add(x.UC_HOOK_CODE,observar,begin=p,end=p)
    geos=json.loads(src.read_text())
    with open('margem9.csv',encoding='utf8') as f:ref={(r['caso'],float(r['sigma_A'])):r for r in csv.DictReader(f)}
    analise=[]
    for caso in ['pp','pn']:
        g=geos[caso]['final']
        assert g[0][2]==.36 and g[0][4]==.06
        for tilt in (.36,.0):
            for sigma in (.05,.059,.060,.061):
                r=rodar(linha(g,sigma,tilt))
                if tilt==.36:
                    rr=ref[caso,sigma]
                    assert (r['sha256'],r['AB_acumulado'],r['status'])==(rr['sha256_9'],float(rr['transicao']),rr['AB'])
                analise.append(dict(caso=caso,inclinacao_A=tilt,sigma_A=sigma,**r))
    salvar('janelas.csv',analise)
    limites=[]
    for a,b in [(158,200),(159,200),(101,127),(160,200),(200,159),(127,101),(105,105),(29,29),(30,30)]:
        r=rodar(sintetico(a,b))
        assert (r['A_contraste'],r['B_contraste'])==(a,b)
        limites.append(dict(A=a,B=b,foco_A=r['foco_A'],foco_B=r['foco_B'],status_A=r['status_A'],status_B=r['status_B'],AB=r['AB_acumulado'],status=r['status']))
    salvar('limites.csv',limites)
    hist=[]
    for i,sigma in enumerate([.06,.061,None]+[.061]*9+[.05]*10):
        t=linha(geos['pp']['final'],sigma,.36) if sigma else np.zeros(21360,dtype='u1')
        r=rodar(t,i==0)
        hist.append(dict(leitura=i+1,sigma_A=sigma,AB_bruto=r.get('AB_bruto'),AB_acumulado=r['AB_acumulado'],status=r['status']))
    salvar('historico.csv',hist)
    print('Janelas, limiares e sequência',len(analise),len(limites),len(hist))
if __name__=='__main__':principal()
