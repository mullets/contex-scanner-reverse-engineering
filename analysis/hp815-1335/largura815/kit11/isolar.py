"""Controle de sensibilidade. Substitui lotes de pixels apenas no sinal sintético."""
from bancada import *
from recorte import raster

def caso(codigo):
    k,tipo=codigo
    geom=entrada[k]['final']
    marca=json.loads((OUT/'marcas.json').read_text())['050'+k]
    assert marca['classe']==2 and marca['geometria']==geom
    m=Janela(True,contador=1)
    d42,d40=(fitz.open(ROOT/'kit'/f'815-{p}.pdf') for p in ('03-R24','04-R25'))
    def render(sec,x,y,delta):
        assert sec==1
        _,_,X,Y,W,H=m.janela(sec,delta)
        a,b=[raster(doc,d,Y/1200,H/1200) for doc in (d42,d40)]
        linhas=np.arange(a.shape[0])
        faixa=(Y/1200+(linhas+.5)/d)*25.4<505
        z=a.copy()
        idx=faixa if tipo=='numeros' else ~faixa
        z[idx]=b[idx]
        deslocada=[v.copy() for v in geom]
        deslocada[0][1]+=y*25.4/d
        return project(z,deslocada,d,x,0)
    v,steps,caps,sends,_,_=ava(d,render,classe=marca['classe'])
    assert v['ok'] and len(steps)==1 and steps[0][0]=='0x43d342'
    return [k,tipo,-sends[-1][0],-v['dy'],v['medidas'][-1][2],steps[-1][3],steps[-1][6]]
def original(k,l):
    r=json.loads((ROOT/f'r{l}/kit11/pacoteA.json').read_text())[k]['424']
    return [k,'R25' if l==40 else 'R24',r['dx'],r['dy_A'],r['ava']['medidas'][-1][2],r['erroY'],r['residuo']]
if __name__=='__main__':
    assert L==40 and nome==''
    rows=[]
    with ProcessPoolExecutor(4) as p:
        testes=list(p.map(caso,[(k,tipo) for k in entrada for tipo in ('numeros','graduacao')]))
    for k in entrada:
        rows += [original(k,42),original(k,40)]+[r for r in testes if r[0]==k]
    with (ROOT/'diag11/isolar.csv').open('w',newline='') as arq:
        w=csv.writer(arq,lineterminator='\n')
        w.writerow('caso sinal dx_B dy_A final_AVA erro_Y residuo_X'.split())
        w.writerows(rows)
    print(*rows,sep='\n')
