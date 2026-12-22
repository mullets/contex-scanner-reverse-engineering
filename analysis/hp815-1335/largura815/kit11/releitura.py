"""Vínculo entre leituras de bancada e as rotinas x86 de emenda dos dois módulos."""
from cadeia11 import *
from ava_releitura import ava
from smvalid import sm
saida=OUT/'releitura'/'kit11'
saida.mkdir(exist_ok=True,parents=True)
from functools import lru_cache
d=424
def rodar(k):
    geom=entrada[k]['final']
    with open('../comum/kit9/leituras.csv',newline='') as f:
        registro,=[r for r in csv.DictReader(f) if (r['serie'],r['caso'],r['fase'],r['cenario'])==(nome[-3:] or '050',k,'final','diagnostico')]
    assert json.loads(registro['geometria'])==geom and registro['A']==registro['B']==registro['AB']=='OK' and registro['divergencias10']=='0'

    from stitch import raster
    doc=fitz.open(pdf)
    orig=pair(doc,d)
    cap={}
    marca=json.loads((OUT/'marcas.json').read_text())[(nome[-3:] or '050')+k]
    classe=marca['classe']
    assert classe==2 and marca["ok"] and marca["geometria"]==geom and marca["pdf"]==sha
    @lru_cache(maxsize=24)
    def quadro(second,x,y,Y):
        deslocada=[geom[0].copy(),geom[1].copy()]
        deslocada[0][1]+=y*25.4/d
        fonte=raster(doc,d,Y/1200,2.5 if second else 4)
        z=project(fonte,deslocada,d,x,0)
        return z,hashlib.sha256(z.tobytes()).hexdigest()
    def render(second,x,y,delta):
        px,py,X,Y,W,H=m.janela(second,delta)
        assert (px,py,X,W,H)==(424,424,22800,4800,3000 if second else 4800)
        z,h=quadro(second,x,y,Y)
        cap.setdefault(fase,[]).append([second,x,y,h,m.contador,Y,delta,hashlib.sha256(m.data).hexdigest()])
        return z

    def etapa(inicio, v, t, c, q, log=None, leituras=None):
        pc,a,b,ey,g,f,e,retry=t[-1]
        fim='0x1ace' if log else '0x43d342'
        ok=bool(entrada[k]['ok'] and v['ok'] and pc==fim and a>=2 and b>=2 and abs(ey)<=1 and abs(e)<=.75 and not retry and (not log or '0x765d' not in log))
        _,x,y=c[-1]
        dados=dict(contador=m.contador,sha256=sha,classe=classe if not log else None,ok=ok,dx=x,dy=y,dy_A=-y,dy_B=0,entrada=geom,ok_t27=entrada[k]['ok'],ava=v,erroY=ey,residuo=e,capturas=c,envios=q,etapas=t)
        if log:dados['log']=log
        if leituras is not None:dados['leituras']=leituras
        if inicio:dados['inicio']=inicio
        return dados

    m=Janela()
    fase='11_vertical'
    vertical,t,c,q,log,porta,leituras=simulate(d,orig,render=render)
    leitura=etapa(None,vertical,t,c,q,log)
    leitura.update(porta=porta,leituras=leituras)
    # O controlador horizontal reutiliza o último quadro vertical e pede dois novos.
    n=len(vertical['medidas'])
    cap['11_horizontal']=cap[fase][n-1:]
    cap['11_vertical']=cap[fase][:n]
    assert [a[:3] for a in cap['11_horizontal']]==c
    x,y=leitura['dx'],leitura['dy']
    def via(tipo,x,y,cl):
        nonlocal m,fase
        m=Janela(True,contador=1)
        fase='SM_vertical_'+tipo
        v=ava(d,lambda second,xx,yy,delta:render(second,xx+x,yy+y,delta),classe=cl)
        fase='SM_horizontal_'+tipo
        r=etapa([x,y] if tipo=='persistido' else None,v,*sm(d,render,y+v['dy'],x,cl,v['referencia']))
        r['classe']=cl
        return r
    pers=via('persistido',x,y,classe)
    direto=via('direto',0,0,classe)
    controle=via('controle',0,0,1)
    return k,leitura,pers,direto,cap,controle
if __name__=='__main__':
    out={p:{} for p in ('teste11','persistido','pacoteA','trilha','controle')}
    with ProcessPoolExecutor(4) as pool:
        for k,*res in pool.map(rodar,entrada):
            for p,r in zip(out,res):
                out[p][k]={str(d):r}
                if p!='trilha':
                    print(nome,k,p,r['ok'],r['dx'],r['dy_A'],r['erroY'],r['residuo'],r['envios'],r['contador'],flush=True)
    if '--conferir' in sys.argv:
        for prefixo,obj in out.items():
            assert json.loads((saida/(prefixo+nome+'.json')).read_text())==obj,prefixo
        print('Equivalência exata na releitura',L,nome)
        raise SystemExit(0)
    for prefixo,obj in out.items():
        arquivo=saida/(prefixo+nome+'.json')
        temp=arquivo.with_suffix('.tmp')
        temp.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
        temp.replace(arquivo)
    with open(saida/('resumo'+nome+'.csv'),'w',newline='') as f:
        w=csv.writer(f)
        w.writerow('serie caso via entrada_X entrada_Yrel inicial_Y final_AVA F8 porta_Y dx_B dy_A erro_Y residuo_X leitura_X envio1 envio2 criterio'.split())
        for k in entrada:
            for via in ['teste11','persistido','pacoteA','controle']:
                r=out[via][k][str(d)]
                v=r['ava']
                w.writerow([nome[-3:] or '050',k,via,*r.get('inicio',[0,0]),v['medidas'][0][2],v['medidas'][-1][2],len(v['F8']),r.get('porta',[''])[0],r['dx'],r['dy_A'],r['erroY'],r['residuo'],r['leituras'][0][0],r['envios'][0][0],r['envios'][1][0],int(r['ok'])])

