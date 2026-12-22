"""Reabre o assistente sem descartar o foco corrigido ou a geometria das câmeras."""
import sys,csv,json
from pathlib import Path
from copy import deepcopy
from concurrent.futures import ProcessPoolExecutor
base=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(base))
from primeiro import bancada as b
def rodar(inp):
    s,k,m=inp
    anterior=json.loads((base/'primeiro'/('direto'+s+'.json')).read_text())[k]
    assert anterior['ok'] and m['aceito'] and m['leituras'][0]['geometria']==anterior['final']
    g=deepcopy(m['leituras'][-1]['geometria'])
    ini=b.norm(g)
    rows=[]
    for modo in ['ajuste','releitura']:
        for cam in range(2):
            ok,row=b.etapa(k,g,cam,modo,modo=='ajuste')
            rows.append(row)
            if modo=='ajuste' and cam==0 and row[5:9]==[54,'3','0x18a6','0x18a7']:continue
            if not ok:break
        if not ok:break
    return s,k,dict(inicial=anterior['inicial'],pos27=anterior['final'],pos9=ini,final=b.norm(g),ok=bool(ok)),rows
if __name__=='__main__':
    m=json.loads((base/'kit9/malha.json').read_text())
    with ProcessPoolExecutor(4) as pool:
        for s in ['050','100']:
            res=list(pool.map(rodar,[(s,r['caso'],r) for r in m if r['serie']==s]))
            assert len(res)==4
            h=(base/'primeiro'/('direto'+s+'.csv')).read_text().splitlines()[0]
            with (base/'kit27'/('direto'+s+'.csv')).open('w')as f:
                f.write(h+'\n')
                for _,_,_,rows in res:csv.writer(f,lineterminator='\n').writerows(rows)
            out={k:d for _,k,d,rows in res}
            (base/'kit27'/('direto'+s+'.json')).write_text(json.dumps(out,indent=1)+'\n')
            print(s,[(k,d['ok'],d['final'])for k,d in out.items()],flush=True)
            assert all(d['ok'] for d in out.values())
