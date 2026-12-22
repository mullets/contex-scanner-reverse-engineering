"""Hipóteses sobre os campos de uma matriz de calibração impressa.
Apenas uma folha independente. Não alterar módulos para testar o equipamento.
"""
from pathlib import Path
import argparse
import json
import numpy as np
from localizar import matrix,HERE

def ler():
    bits=matrix(HERE.parent)
    left=bits[2:18,:16]
    words=left.astype(int)@(1<<np.arange(15,-1,-1))
    contagens=left[:7].sum(1).tolist()
    extra=int(words[7])
    # A interpretação do byte de fração é ambígua em razão do arredondamento impresso.
    def valores(d):
        return [float((-1 if w&32768 else 1)*(((w>>8)&127)+(w&255)/d)) for w in words[1:7]]
    def render(d):
        return [f'{v:.1f}' for v in valores(d)]
    alvo=['95.4','-0.5','2.3','24.0','-0.0','-0.8']
    opcoes=[d for d in range(1,1025) if render(d)==alvo]
    # Entre as faixas contíguas de palavras anteriores, quais dão a mesma soma?
    faixas=[[a+1,b] for a in range(7) for b in range(a+1,8) if sum(contagens[a:b])==extra]
    assert extra==41 and faixas==[[1,7]] and render(255)==alvo
    alteracoes_simples=0
    for i in range(128):
        novo=left[:8].copy()
        novo.flat[i]=~novo.flat[i]
        alteracoes_simples+=int(novo[:7].sum()!=int(novo[7].astype(int)@(1<<np.arange(15,-1,-1))))
    assert alteracoes_simples==128
    return dict(folhas_independentes=1,identificador='R220702 / 180119',
                palavras_esquerda=[f'{w:04X}' for w in words[:8]],
                contagens_16_bits=contagens,soma=sum(contagens),campo_extra=extra,
                intervalos_contiguos_com_a_mesma_soma=faixas,
                inversoes_individuais_que_rompem_a_igualdade=alteracoes_simples,
                referencia_impressa=alvo,
                hipoteses_fracao={d:render(d) for d in (254,255,256)},
                divisores_inteiros_compativeis_testados_de_1_a_1024=opcoes,
                conclusao='A igualdade é observada. O papel do campo e a regra de conversão interna continuam desconhecidos.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--saida',type=Path,default=HERE)
    args=p.parse_args()
    r=json.dumps(ler(),indent=2,ensure_ascii=False)
    args.saida.mkdir(exist_ok=True,parents=True)
    (args.saida/'cabecalho.json').write_text(r+'\n',encoding='utf-8')
    print(r)
