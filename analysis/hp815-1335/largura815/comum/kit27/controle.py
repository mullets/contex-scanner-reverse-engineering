"""Controle isolado sem a etapa de ajuste fino. Não alimenta a sequência principal."""
from largura import *
if __name__=='__main__':
    g=json.loads((base/'primeiro/direto100.json').read_text())
    with ProcessPoolExecutor(2) as pool:
        res=list(pool.map(caso,[(k,0,g[k]['final']) for k in ['pp','pn']]))
    (base/'kit27/sem_refinar.json').write_text(json.dumps(res,indent=1)+'\n')
    for r in res:print(r['caso'],r['final'],r['ok27'],r['ok9'],r['leituras'])
