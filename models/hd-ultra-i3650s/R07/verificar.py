"""Compara a arte entregue com os ensaios de espessura e testa a leitura da identificação."""

from pathlib import Path
import sys, json, argparse, hashlib, csv

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "cor"))
from espessura import recorte, modelo, vetor, CASOS, fitz
from bateria import ler_kit, Tarefa, raster
import numpy as np


def verificar(dll, saida):
    saida.mkdir(exist_ok=True, parents=True)
    _, _, ref = ler_kit(next((root / "r06" / "r05" / "entradas").glob("*R04B.zip")))
    result = {}
    for f in sorted((root / "folhas").glob("*R07.pdf")):
        with fitz.open(f) as doc, fitz.open(root / "r06" / "folhas" / f.name.replace("R07", "R04")) as ant:

            def conteudo(livro, termo):
                return sorted(
                    d
                    for k in range(1, livro.xref_length())
                    if livro.xref_is_stream(k) and termo in (d := livro.xref_stream(k)) and b" Tj" in d
                )

            if "A4" in f.name:
                with fitz.open(next((root / "folhas").glob("*Full*pdf"))) as full:
                    origem = full[0].read_contents()
                    assert any(
                        doc.xref_stream(i) == origem
                        for i in range(1, doc.xref_length())
                        if doc.xref_is_stream(i)
                    )
                janelas = [x for x in doc[0].get_xobjects() if x[2] == 0]
                assert len(janelas) == 7
                for k, n, c, box in janelas:
                    matrix = list(map(float, doc.xref_get_key(k, "Matrix")[1][1:-1].split()))
                    assert np.allclose(matrix[:4], [1, 0, 0, 1])
                k, _, _, box = janelas[0]
                a = fitz.Rect(*map(float, doc.xref_get_key(k, "BBox")[1][1:-1].split())) * (25.4 / 72)
                assert np.allclose(
                    [a.x0, 593 - a.y1, a.x1, 593 - a.y0], [19.1, 50.8, 222.3, 228.6], atol=0.001
                )
                b = fitz.Rect(box) * (25.4 / 72)
                assert np.allclose([b.x0, 297 - b.y1, b.x1, 297 - b.y0], [3.4, 18.2, 206.6, 196], atol=0.001)
                assert np.allclose(
                    [doc[0].rect.width * 25.4 / 72, doc[0].rect.height * 25.4 / 72], [210, 297]
                )
                result[f.name] = dict(
                    sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                    dimensoes_mm=[210, 297],
                    janelas_1_1=7,
                    recorte_IT8_mm=[3.4, 18.2, 203.2, 177.8],
                )
                continue
            original = conteudo(ant, b"R04")
            atual = conteudo(doc, b"R07")
            assert (
                sorted(
                    d.replace(b"n 45 425 156.5 105 re f*", b"n 44.75 424.75 157 105.5 re f*").replace(
                        b"R04", b"R07"
                    )
                    for d in original
                )
                == atual
                and atual
            )
            assert ant[0].rect == doc[0].rect
            item = result[f.name] = dict(
                sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                dimensoes_mm=[round(z * 25.4 / 72, 3) for z in [doc[0].rect.width, doc[0].rect.height]],
                fluxos_conferidos=len(atual),
            )
            if "Full" not in f.name:
                continue

            def faixa(livro):
                pix = livro[0].get_pixmap(
                    clip=fitz.Rect(0, 496, 1105, 523) * (72 / 25.4), dpi=600, colorspace=fitz.csGRAY
                )
                return hashlib.sha256(pix.samples_mv).hexdigest()

            assert faixa(doc) == faixa(ant)
            item["sha_faixa_496_523_600"] = faixa(doc)
            l = Tarefa(dll)
            v = l.processar(lambda x, y, w, h, dpi: raster(doc, x, y, w, h, dpi, 42))
            item["codigo"] = {
                "retorno": v["retorno"],
                "IT8": v["IT8"],
                "celulas": int(ref.size),
                "erros": int(np.count_nonzero((l.amostras < v["limiar"]) != ref)),
            }
            assert item["codigo"]["erros"] == 0 and v["retorno"] == 0
            print(item, flush=True)
            a = list(csv.DictReader((root / "cor" / "espessura.csv").open()))
            b = list(csv.DictReader((root / "cor" / "espessura_cadeia.csv").open()))
            item["casos"] = {}
            for ppi in (200, 300, 400, 600, 1200):
                base = recorte(doc, ppi)
                for nome, p in CASOS.items():
                    im = modelo(vetor(doc, base, ppi, p), ppi, p)
                    h = hashlib.sha256(im).hexdigest()
                    del im
                    esperado = [
                        r
                        for r in a + b
                        if int(r["ppi"]) == ppi and r["caso"] == nome and r["espessura_mm"] == "0.75"
                    ]
                    assert len(esperado) == 1 + (nome == "base") and all(
                        h == r["sha256_pixels"] for r in esperado
                    ), (ppi, nome, h)
                    item["casos"][str(ppi) + "_" + nome] = h
                del base
                print(ppi, "OK", flush=True)
    (saida / "pdfs.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dll", type=Path)
    ap.add_argument("saida", type=Path)
    args = ap.parse_args()
    verificar(args.dll, args.saida)
