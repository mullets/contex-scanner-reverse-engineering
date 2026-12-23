"""Ajuste e verificação em 45 condições da folha final. Nenhum acesso ao scanner."""

from espessura import CASOS, entradas, modelo, recorte, vetor, executar, fitz
from pathlib import Path
import argparse, hashlib, json, gc

r = Path(__file__).resolve().parents[1]


def executar_ppi(dll, saida, ppi):
    saida.mkdir(exist_ok=True, parents=True)
    img, tab, _ = entradas(dll)
    pdf = next((r / "folhas").glob("*Full*R07.pdf"))
    nomepdf = pdf.name
    ref = json.loads((r / "checagens" / "pdfs.json").read_text())[nomepdf]
    assert hashlib.sha256(pdf.read_bytes()).hexdigest() == ref["sha256"]
    resultados = []
    with fitz.open(pdf) as livro:
        base = recorte(livro, ppi)
        for nome, param in CASOS.items():
            im = modelo(vetor(livro, base, ppi, param), ppi, param)
            h = hashlib.sha256(im).hexdigest()
            assert ref["casos"][str(ppi) + "_" + nome] == h
            a, _ = executar(img, tab, im, ppi, nome, param)
            a.update(origem=nomepdf, hash_entrada=h)
            resultados.append(a)
            print(ppi, nome, a["etapa"], a["codigo"], (a["verificacao"] or {}).get("ale"), flush=True)
            del im
            gc.collect()
            (saida / ("cadeia_" + str(ppi) + ".json")).write_text(
                json.dumps(resultados, ensure_ascii=False, indent=2) + "\n"
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dll", type=Path)
    p.add_argument("saida", type=Path)
    p.add_argument("--ppi", type=int, nargs="+", default=[200, 300, 400, 600, 1200])
    a = p.parse_args()
    for ppi in a.ppi:
        executar_ppi(a.dll, a.saida, ppi)
