"""Geometria das réguas externas da bobina R04. Nunca emite aprovação de impressão."""
import argparse
import csv
import itertools
import json
import math
from pathlib import Path
import re
import sys
import numpy as np

PONTOS = {
    'A': (6.45, 72.5), 'B': (603.15, 72.5), 'C': (603.15, 1072.5), 'D': (6.45, 1072.5),
    'E': (54.8, 14.), 'F': (554.8, 14.), 'G': (554.8, 1131.), 'H': (54.8, 1131.)
}
PARES = 'AD BC EF HG AB DC EH FG AC BD EG FH AE BF CG DH'.split()
CABECALHO = ['par', 'distancia_mm', 'erro_maximo_mm']
AVISO = ('Diagnóstico geométrico dos pontos externos. Não verifica o miolo, as cores, o corte, '
         'a identificação dos pontos ou a aceitação pelo scanner. Os intervalos dependem dos erros informados.')


def numero(t):
    if not re.fullmatch(r'[0-9]+(?:[.,][0-9]+)?', t.strip()):
        raise ValueError('Preencha a medida e o erro máximo em mm, sem milhar ou unidade.')
    v = float(t.strip().replace(',', '.'))
    if not 0 < v < 1000000:
        raise ValueError('Valor fora da faixa de cálculo em milímetros.')
    return v


def ler(f):
    it = csv.reader(f, delimiter=';', strict=True)
    if next(it, None) != CABECALHO:
        raise ValueError('Use o cabeçalho fornecido, separado por ponto e vírgula.')
    dados = {}
    for i, row in enumerate(it, 2):
        if len(row) != 3:
            raise ValueError(f'Linha {i} sem as três colunas esperadas.')
        k = row[0].strip()
        if k not in PARES or k in dados:
            raise ValueError(f'Linha {i} com par desconhecido ou repetido.')
        try:
            dados[k] = tuple(map(numero, row[1:]))
        except ValueError as e:
            raise ValueError(f'Linha {i}. {e}') from e
    return dados


# Nos dois eixos, G é a matriz de produtos escalares dos vetores impressos
# correspondentes a 1 mm. Para cada (dx,dy), d² = dx² Gxx + dy² Gyy + 2 dx dy Gxy.
DELTA = np.array([np.subtract(PONTOS[b], PONTOS[a]) for a,b in PARES])
NOM = np.linalg.norm(DELTA, axis=1)
u,v = (DELTA / NOM[:,None]).T
M = np.column_stack([u*u,v*v,2*u*v])
# Normais paralelas têm o mesmo modelo. A junção de restrições ocorre na avaliação.
DIRECOES, grupo = np.unique(np.round(M, 13), axis=0, return_inverse=True)
grupo = grupo.ravel()
TRIPLAS = np.array(list(itertools.combinations(range(len(DIRECOES)), 3)))
TRIPLAS = TRIPLAS[abs(np.linalg.det(DIRECOES[TRIPLAS])) > 1e-10]
INV = np.linalg.inv(DIRECOES[TRIPLAS])
SELECAO = np.array(list(itertools.product([0,1],repeat=3)))[:,None,:]
EPS = 1e-10


def vertices(lo, hi):
    """Interseção limitada em 3D, por todos os trios de planos independentes."""
    limites = np.array([[lo[grupo==j].max(),hi[grupo==j].min()] for j in range(len(DIRECOES))])
    if np.any(limites[:,0] > limites[:,1]+EPS):
        return np.empty((0,3))
    rhs = limites[TRIPLAS,SELECAO]
    g = np.einsum('nij,knj->kni',INV,rhs).reshape(-1,3)
    d = g @ M.T
    return g[np.all((lo-EPS <= d) & (d <= hi+EPS), axis=1)]


def faixa(a):
    # Arredondamento para fora dos extremos, em 6 casas.
    return [math.floor(min(a)*1e6)/1e6,math.ceil(max(a)*1e6)/1e6]


def avaliar(dados):
    if set(dados) != set(PARES):
        raise ValueError('Preencha uma única vez cada um dos 16 pares da ficha.')
    m,e = np.array([dados[k] for k in PARES],dtype=float).T
    if not (np.isfinite(m).all() and np.isfinite(e).all() and
            (m > e).all() and (e > 0).all() and (m<1e6).all()):
        raise ValueError('Cada erro deve ser positivo e menor que a medida em mm.')
    r = {'aviso':AVISO,
         'medidas':{k:dict(nominal_mm=round(n,6),lido_mm=d,erro_maximo_mm=b,
                         desvio_mm=round(d-n,6)) for k,n,d,b in zip(PARES,NOM,m,e)},
         'pares_afastados_do_nominal': [k for k,n,d,b in zip(PARES,NOM,m,e) if abs(d-n)>b+1e-8],
         'diferencas_diagonais_mm':{f'{a} menos {b}':round(dados[a][0]-dados[b][0],6)
                                     for a,b in [('AC','BD'),('EG','FH')]}}
    lo,hi = ((m-e)/NOM)**2, ((m+e)/NOM)**2
    g = vertices(lo,hi)
    if not len(g):
        r['diagnostico'] = 'incompativel_com_modelo_afim'
        r['acao'] = 'Confira os pontos, as leituras e os erros informados. Procure deformação local.'
        return r
    if np.any(g[:,:2] <= EPS) or np.any(g[:,0]*g[:,1]-g[:,2]**2 <= EPS):
        r['diagnostico'] = 'inconclusivo'
        r['acao'] = 'Intervalos incluem uma geometria degenerada. Confira unidades e incerteza.'
        return r
    sx,sy = np.sqrt(g[:,:2]).T
    # Limites conservadores. Não se supõe que todos os extremos sejam simultâneos.
    produtos = [sx.min()*sy.min(),sx.max()*sy.max()]
    cos = [q/a for q in [g[:,2].min(),g[:,2].max()] for a in produtos]
    ang = [math.degrees(math.acos(max(-1,min(1,t)))) for t in cos]
    r.update(desvio_transversal_pct=faixa(100*(sx-1)), desvio_longitudinal_pct=faixa(100*(sy-1)),
             angulo_direita_baixo_graus=faixa(ang))
    eventuais = []
    for k,t in [('transversal',sx),('longitudinal',sy)]:
        if t.max()<1-EPS: eventuais.append(f'contração {k}')
        if t.min()>1+EPS: eventuais.append(f'expansão {k}')
    if min(cos)>EPS or max(cos)<-EPS: eventuais.append('desvio de esquadro')
    r['efeitos_isolados'] = eventuais
    if not r['pares_afastados_do_nominal']:
        r['diagnostico'] = 'indistinguivel_do_nominal_nos_pontos'
    else:
        r['diagnostico'] = 'desvio_compativel_com_modelo_afim'
    return r


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('arquivo',type=Path,help='Ficha CSV preenchida em mm')
    a = p.parse_args()
    try:
        with a.arquivo.open(encoding='utf-8-sig',newline='') as f:
            r = avaliar(ler(f))
    except (ValueError,OSError,csv.Error) as err:
        p.error(str(err))
    print(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False))
    if r['diagnostico'] in ['inconclusivo','incompativel_com_modelo_afim']:
        sys.exit(1)

if __name__=='__main__':
    main()
