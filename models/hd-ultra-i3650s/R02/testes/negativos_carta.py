"""Três controles negativos da carta. Modifica apenas cópias temporárias."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf

from carta import ler_it8, ler_pdf


def testar(pdf, it8):
    tabela = ler_it8(it8)
    ler_pdf(pdf, tabela)
    mutacoes = [
        ('ID duplicado', b'%CAMP_A1\n', b'%CAMP_B1\n', 'Amostra ausente ou duplicada'),
        ('L* de A1 alterado em 0,01', b'/Lab8 cs 20.58', b'/Lab8 cs 20.59', 'Lab incorreto em A1'),
        ('A1 deslocada uma coluna', b'51.75 516.75 6.5', b'58.25 516.75 6.5',
         'Deslocamento ou troca de posição no PDF'),
    ]
    resultado = {}
    with TemporaryDirectory() as tmp:
        for i, (rotulo, antes, depois, erro) in enumerate(mutacoes):
            copia = Path(tmp) / f'negativo{i}.pdf'
            with pymupdf.open(pdf) as doc:
                obj = doc[0].get_contents()[0]
                fonte = doc.xref_stream(obj)
                if antes not in fonte:
                    raise RuntimeError(f'Desenho incompatível com o controle de {rotulo}')
                doc.update_stream(obj, fonte.replace(antes, depois, 1))
                doc.save(copia)
            try:
                ler_pdf(copia, tabela)
            except ValueError as exc:
                if str(exc) != erro:
                    raise
                resultado[rotulo] = str(exc)
            else:
                raise RuntimeError(f'Anomalia não detectada em {rotulo}')
    return resultado


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('it8', type=Path)
    cli.add_argument('pdf', type=Path)
    cli.add_argument('--saida', type=Path)
    args = cli.parse_args()
    texto = json.dumps(testar(args.pdf, args.it8), ensure_ascii=False, indent=2)
    if args.saida:
        args.saida.write_text(texto + '\n', encoding='utf-8')
    print(texto)
