"""Gera a prova R21 alterando a pintura do marcador V2 e as identificações da revisão."""
import fitz
from pathlib import Path
import re
import hashlib
import sys

R20 = 'CAMP_HP815_4200_Contex_R20.pdf'
R21 = 'CAMP_HP815_4200_Contex_R21.pdf'
SHA20 = '35b27be2ea3787b577a17cee67ea45b697afbe5aa1463509888b54c740c439b0'

def gerar(entrada, saida):
    assert hashlib.sha256(Path(entrada).read_bytes()).hexdigest() == SHA20
    with fitz.open(entrada) as doc:
        pg = doc[0]
        ref, = pg.get_contents()
        orig = pg.read_contents()
        celulas = list(re.finditer(rb'n ([\d.]+ [\d.]+ 1\.5 1\.5 re) f\*\n', orig))
        assert len(celulas) == 204 and len({m[1] for m in celulas}) == 204
        assert all(orig[a.end():b.start()] == b'0 0 0 1 k\n' * 2
                   for a, b in zip(celulas, celulas[1:]))
        # Um único preenchimento não nulo, mesma lista de 204 quadrados de 1,5 mm.
        novo = (orig[:celulas[0].start()] + b'n ' + b'\n'.join(m[1] for m in celulas)
                + b' f\n' + orig[celulas[-1].end():])
        assert novo.count(b'R20') == 3
        doc.update_stream(ref, novo.replace(b'R20', b'R21'))
        doc.set_metadata(dict(doc.metadata, title=doc.metadata['title'].replace('R20','R21')))
        doc.save(saida, deflate=True, no_new_id=True)
    with fitz.open(saida) as doc:
        assert doc[0].read_contents() == novo.replace(b'R20', b'R21')
    print(saida, hashlib.sha256(Path(saida).read_bytes()).hexdigest())

if __name__ == '__main__':
    gerar(sys.argv[1] if len(sys.argv)>1 else '../'+R20, sys.argv[2] if len(sys.argv)>2 else R21)
