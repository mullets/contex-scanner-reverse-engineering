"""Cópia de prova com somente a moldura externa ampliada em 0,25 mm por lado e versão identificada."""

from pathlib import Path
import pymupdf as fitz
import argparse
from prova import prova

r = Path(__file__).resolve().parents[1]


def gerar(out):
    out.mkdir(exist_ok=True, parents=True)
    antigo = b"n 45 425 156.5 105 re f*"
    novo = b"n 44.75 424.75 157 105.5 re f*"
    for f in sorted((r / "r06" / "folhas").glob("*R04.pdf")):
        if "A4" in f.name:
            continue
        g = out / f.name.replace("R04", "R07")
        with fitz.open(f) as doc:
            assert doc.page_count == 1
            n = 0
            for i in range(1, doc.xref_length()):
                if not doc.xref_is_stream(i):
                    continue
                data = doc.xref_stream(i)
                if b"R04" not in data or b" Tj" not in data:
                    continue
                if antigo in data:
                    assert b"n 45.5 425.5 155.5 104 re f*" in data
                    n += data.count(antigo)
                data = data.replace(antigo, novo).replace(b"R04", b"R07")
                doc.update_stream(i, data)
            assert n == 1
            doc.set_metadata(
                {
                    **doc.metadata,
                    "title": g.stem.replace("_", " "),
                    "subject": "Prova experimental para o i3650s. Carta com moldura de 0,75 mm. Sem validação física.",
                }
            )
            doc.save(g, deflate=True, garbage=3)
        with fitz.open(g) as x, fitz.open(f) as y:
            assert x[0].rect == y[0].rect and "R07" in x[0].get_text()
            assert x[0].get_text().replace("R07", "R04") == y[0].get_text()
            print(g.name, tuple(round(z * 25.4 / 72, 2) for z in x[0].rect))

    prova(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("destino", type=Path)
    gerar(p.parse_args().destino)
