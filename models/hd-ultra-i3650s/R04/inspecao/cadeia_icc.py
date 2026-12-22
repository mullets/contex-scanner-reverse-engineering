"""Compara o envio direto em Lab e por intermediários RGB no mesmo perfil de saída."""
import argparse
import csv
from pathlib import Path

from prova_icc import (TODOS, carregar, perfil, converter, estrutura, ler_entradas,
                       de00, np, exigir)


def cadeia(it8, pdf, destino_icc, espacos_rgb, destino):
    lib = carregar()
    _, alvos, _, _ = ler_entradas(it8, pdf)
    rotas = {}
    linhas = []
    with perfil(lib, None) as lab, perfil(lib, destino_icc.read_bytes()) as saida:
        exigir(estrutura(lib, saida)[0] in ('CMYK', 'RGB'), 'Perfil de saída incompatível')

        def imprimir(origem, entrada):
            meio = converter(lib, origem, saida, entrada, np.uint16, 3)
            return converter(lib, saida, lab, meio, np.float64, 3)

        base = imprimir(lab, alvos)
        rotas['Lab'] = base
        for i, rgb_icc in enumerate(espacos_rgb, 1):
            with perfil(lib, rgb_icc.read_bytes()) as rgb:
                exigir(estrutura(lib, rgb)[0] == 'RGB', 'Intermediário deve ser RGB')
                for bits, tipo in [(8, np.uint8), (16, np.uint16)]:
                    inter = converter(lib, lab, rgb, alvos, tipo, 3)
                    rotas[f'RGB{i:02d}_{bits}'] = imprimir(rgb, inter)
    base_de = de00(alvos, base)
    for caminho, lab_lido in rotas.items():
        todos = de00(alvos, lab_lido)
        carta = todos[:288]
        distancia = de00(base, lab_lido)[:288]
        linhas.append(dict(rota=caminho, media=round(float(carta.mean()), 6),
                           p95=round(float(np.percentile(carta, 95)), 6),
                           maximo=round(float(carta.max()), 6), pior_id=TODOS[carta.argmax()],
                           W=round(float(todos[288]), 6), B=round(float(todos[289]), 6),
                           distancia_maxima_ao_envio_direto=round(float(distancia.max()), 6),
                           pior_aumento_de_erro=round(float(np.max(carta-base_de[:288])), 6)))
    with destino.open('x', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, list(linhas[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(linhas)
    print('Perfil de saída', destino_icc.name)
    print('Intermediários em ordem', ', '.join(r.name for r in espacos_rgb))
    print('Rotas', len(linhas))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('it8', type=Path)
    cli.add_argument('pdf', type=Path)
    cli.add_argument('saida_icc', type=Path)
    cli.add_argument('rgb', type=Path, nargs='+')
    cli.add_argument('--csv', type=Path, required=True)
    opt = cli.parse_args()
    cadeia(opt.it8, opt.pdf, opt.saida_icc, opt.rgb, opt.csv)
