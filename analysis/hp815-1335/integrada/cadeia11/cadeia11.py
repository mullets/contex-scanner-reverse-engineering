"""Estado de saída do teste 27 na aquisição de emenda 02885, sem novo ajuste mecânico."""
import sys,csv,hashlib,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import fitz
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'serie11'))
from continuar11 import project
from sim11 import pair,simulate
pdf=Path('../alvo/CAMP_HP815_4200_Contex_R24.pdf')
assert hashlib.sha256(pdf.read_bytes()).hexdigest()=='aac64ad8245aef630ee2dbbcbf2d4db0b5b9c59af5634afeaf98647dbec6ba23'
nome='direto100' if '--direto100' in sys.argv else ''
entrada=json.loads(Path('../cadeia27/'+(nome or 'estados')+'.json').read_text())
def configurar(k,d):
    geom=entrada[k]['final']
    with fitz.open(pdf) as doc: orig=pair(doc,d)
    z=[project(a,geom,d) for a in orig]
    def render(second,x,y):
        if x or y:return project(orig[second],geom,d,x,y)
        return z[second].copy()
    return geom,z,render
def rodar(arg):
    k,d=arg
    geom,z,render=configurar(k,d)
    t,c,q,log=simulate(d,z,0,0,2,4,render)
    pc,a,b,ey,g,f,e,retry=t[-1]
    ok=bool(entrada[k]['ok'] and pc=='0x1ace' and '0x765d' not in log and a>=2 and b>=2 and abs(ey)<=1 and abs(e)<=.75 and not retry)
    assert len(c)==log.count('0x7160')
    _,x,y=c[-1]
    return k,d,dict(ok=ok,dx=x,dy=y,entrada=geom,ok_t27=entrada[k]['ok'],camara='B',erroY=ey,residuo=e,capturas=c,envios=q,etapas=t,log=log)
if __name__=='__main__':
    out={k:{} for k in entrada}
    with ProcessPoolExecutor(4) as pool,open('juncao'+nome+'.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow('serie ppi dx_B dy_B erroY residuo tentativas ok capturas envios'.split())
        for k,d,r in pool.map(rodar,[(k,d) for d in (200,421,300,400,600) for k in entrada]):
            out[k][str(d)]=r
            w.writerow([k,d,r['dx'],r['dy'],r['erroY'],r['residuo'],len(r['etapas']),int(r['ok']),str(r['capturas']),str(r['envios'])])
            f.flush()
    Path('juncao'+nome+'.json').write_text(json.dumps(out,indent=2)+'\n')
