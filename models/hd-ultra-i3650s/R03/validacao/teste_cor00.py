"""Testa o CSV em diretório temporário. A verificação Little CMS é opcional."""
import argparse
import csv
import ctypes as ct
from ctypes.util import find_library
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from cor00 import TODOS, de00, ler_entradas, medir, validar


def lcms(prova):
    nome = find_library('lcms2')
    validar(nome, 'Instale a biblioteca compartilhada Little CMS 2')
    lib = ct.CDLL(nome)
    f = lib.cmsCIE2000DeltaE
    f.restype = ct.c_double
    f.argtypes = [ct.POINTER(ct.c_double)]*2 + [ct.c_double]*3
    tripla = ct.c_double*3
    # Um ciclo deslocado, um par por alvo, sem aleatoriedade.
    vizinho = np.roll(prova, 23, axis=0)
    ref = np.array([f(tripla(*a), tripla(*b), 1., 1., 1.) for a, b in zip(prova, vizinho)])
    dif = abs(de00(prova, vizinho)-ref).max()
    validar(dif < 1e-9, 'Divergência numérica de Little CMS')
    return dict(versao=lib.cmsGetEncodedCMMversion(), pares=len(ref), erro_maximo=float(f'{dif:.2g}'))


def testar(prova):
    casos = {}
    with TemporaryDirectory() as tmp:
        src = Path(tmp)/'leituras.csv'
        dst = Path(tmp)/'saida.csv'
        def gerar(linhas):
            with src.open('w', newline='', encoding='utf-8') as f:
                csv.writer(f).writerows(linhas)
        cab = [['ID', 'L', 'a', 'b']]
        linhas = [[tag, *lab] for tag, lab in zip(TODOS, prova)]
        gerar(cab + linhas[::-1])
        res = medir(src, prova, dst)
        validar(res['dE00']['maximo'] == res['dE00']['W'] == res['dE00']['B'] == 0, 'Identidade')
        casos['identidade_290_em_ordem_inversa'] = 'OK'
        dst.unlink()
        gerar(cab + [[tag, l+3, a, b] for tag, l, a, b in linhas])
        medir(src, prova, dst)
        with dst.open(encoding='utf-8') as f:
            saida = list(csv.DictReader(f))
        validar(len(saida) == 290 and all(float(x['DeltaE76']) == 3 and
                0 < float(x['DeltaE00']) <= 3 for x in saida), 'Desvio conhecido')
        casos['L_mais_3_290_entradas'] = 'OK'
        dst.unlink()
        for tipo, valor in [('sem_W', cab + linhas[:-2] + linhas[-1:]), ('repetido', cab + linhas + linhas[:1]),
                            ('desconhecido', cab + [['A99', 10, 0, 0]] + linhas[1:]),
                            ('nao_finito', cab + [['A1', 'nan', 0, 0]] + linhas[1:]),
                            ('luminosidade', cab + [['A1', 101, 0, 0]] + linhas[1:]),
                            ('cabecalho_incorreto', [['ID', 'a', 'L', 'b']] + linhas)]:
            gerar(valor)
            try:
                medir(src, prova, dst)
            except ValueError:
                validar(not dst.exists(), 'Arquivo parcial')
                casos[tipo] = 'recusado'
            else:
                raise RuntimeError('Entrada inválida aceita em ' + tipo)
    return casos


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('it8', type=Path)
    cli.add_argument('pdf', type=Path)
    cli.add_argument('--lcms', action='store_true')
    cli.add_argument('--json', type=Path)
    args = cli.parse_args()
    _, prova, _, _ = ler_entradas(args.it8, args.pdf)
    resultados = {'csv_simulado': testar(prova)}
    if args.lcms:
        resultados['comparacao_littlecms'] = lcms(prova)
    texto = json.dumps(resultados, indent=2, ensure_ascii=False, allow_nan=False)
    if args.json:
        args.json.write_text(texto+'\n', encoding='utf-8')
    print(texto)
