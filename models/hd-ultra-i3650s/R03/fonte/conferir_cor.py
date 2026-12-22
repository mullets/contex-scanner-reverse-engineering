"""Compara leituras Lab D50/2° com os 288 alvos e as faixas W e B.

Saída em CSV na saída padrão e resumo em stderr. Nenhuma tolerância implícita.
"""
import argparse
import csv
import math
from pathlib import Path
import statistics
import sys
from folha import read_it8, WHITE, BLACK


def comparar(it8, leituras, saida=sys.stdout):
    ref=read_it8(it8.read_bytes())
    ref.update(W=WHITE, B=BLACK)
    medido={}
    with leituras.open(encoding='utf-8-sig',newline='') as f:
        records=csv.DictReader(f)
        if records.fieldnames!=['ID','L','a','b']:
            raise ValueError('Use as colunas ID,L,a,b nessa ordem.')
        for row in records:
            if None in row or any(not s or not s.strip() for s in row.values()):
                raise ValueError('Linha com campos a mais ou em branco.')
            tag=row['ID'].strip()
            if tag in medido or tag not in ref:
                raise ValueError('ID repetido ou desconhecido ' + tag)
            lab=tuple(float(row[k]) for k in ('L','a','b'))
            if not all(map(math.isfinite,lab)) or not 0<=lab[0]<=100:
                raise ValueError('Leitura Lab inválida em ' + tag)
            medido[tag]=lab
    if ref.keys()!=medido.keys():
        raise ValueError('Faltam leituras de ' + ', '.join(sorted(ref.keys()-medido.keys())))
    w=csv.writer(saida)
    w.writerow(['ID','dL','da','db','DeltaE76'])
    desvios={}
    for tag,t in ref.items():
        delta=[v-r for v,r in zip(medido[tag],t)]
        desvios[tag]=math.dist(t,medido[tag])
        w.writerow([tag]+[f'{d:.4f}' for d in delta+[desvios[tag]]])
    print('Faixas W e B, ΔE76 %.3f e %.3f'%(desvios.pop('W'),desvios.pop('B')),file=sys.stderr)
    pior=max(desvios,key=desvios.get)
    print('288 amostras, ΔE76 médio %.3f, máximo %.3f em %s.'%(
        statistics.mean(desvios.values()),desvios[pior],pior),file=sys.stderr)
    return desvios


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('it8',type=Path)
    parser.add_argument('leituras',type=Path,help='CSV com ID,L,a,b e ponto decimal')
    args=parser.parse_args()
    comparar(args.it8,args.leituras)
