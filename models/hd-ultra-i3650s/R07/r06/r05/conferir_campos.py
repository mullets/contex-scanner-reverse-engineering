"""Compara a resposta das rotinas ao pixel central do PDF rasterizado, sem estimar a cor de um papel real."""

from pathlib import Path
import csv, argparse
import numpy as np
import pymupdf as fitz
from carta import ler_kit, rgb
from testar_carta import linear


def main(kit, out):
    b, _, _ = ler_kit(kit)
    doc = fitz.open(stream=b, filetype="pdf")
    with (out / "centros.csv").open(encoding="utf8") as f:
        data = list(csv.DictReader(f))
    result = []
    for ppi in (200, 300, 400, 600, 1200):
        im = rgb(doc, ppi)
        for modo in ("R04_RGB", "R04_linear"):
            fichas = [i for i in data if i["fonte"] == modo and int(i["ppi"]) == ppi]
            centros = np.asarray([[float(i["x_prev_mm"]), float(i["y_prev_mm"])] for i in fichas])
            xy = (centros * ppi / 25.4).astype(int) - np.floor(
                np.array([19.1, 50.8]) * ppi / 25.4
            ).astype(int)
            alvo = im[xy[:, 1], xy[:, 0]]
            if modo == "R04_linear":
                alvo = linear(alvo)
            medido = np.asarray([[float(i[ch]) for ch in "RGB"] for i in fichas])
            for i, esp, obt in zip(fichas, alvo, medido):
                result.append(
                    dict(
                        ppi=ppi,
                        fonte=modo,
                        rotina=i["rotina"],
                        campo=i["campo"],
                        max_abs_8bits=round(float(np.max(np.abs(esp - obt))), 4),
                        **dict(zip("RGB", map(int, esp)))
                    )
                )
    with (out / "cores_pdf.csv").open("w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=list(result[0].keys()))
        w.writeheader()
        w.writerows(result)
    e = [x["max_abs_8bits"] for x in result]
    print("Amostras", len(e), "erro máximo", max(e), "acima de 1 nível", sum(x > 1 for x in e))
    print(sorted(result, key=lambda r: r["max_abs_8bits"], reverse=True)[:3])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("kit", type=Path)
    p.add_argument("resultados", type=Path)
    a = p.parse_args()
    main(a.kit, a.resultados)
