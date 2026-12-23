"""Gera e confere os centros físicos de medição na R07 inteira e na prova A4."""

import csv
import sys
from pathlib import Path
import pymupdf as fitz

raiz = Path(__file__).resolve().parents[1]
ref = raiz / "r06" / "r05" / "entradas" / "R220702.it8"
dados = ref.read_text(encoding="ascii").split("BEGIN_DATA\n")[1].split("END_DATA")[0]
ids = [linha.split()[0] for linha in dados.splitlines() if linha.strip()]
assert len(ids) == len(set(ids)) == 288
ids += ["W", "B"]


def centro(nome):
    if nome == "W":
        return (552.5, 245.25, 114.0, 219.0)
    if nome == "B":
        return (552.5, 348.75, 170.0, 219.0)
    if nome.startswith("GS"):
        x, y = 48.5 + 6.5 * int(nome[2:]), 161.0
    else:
        x, y = 55.0 + 6.5 * (int(nome[1:]) - 1), 73.0 + 6.5 * (ord(nome[0]) - ord("A"))
    # Janela do PDF original em (19,1, 50,8), impressa no A4 em (3,4, 18,2).
    return x, y, x - 15.7, y - 32.6


def ler(doc, x, y):
    rec = fitz.Rect(x - 0.75, y - 0.75, x + 0.75, y + 0.75) * (72 / 25.4)
    rgb = doc[0].get_pixmap(clip=rec, dpi=150, colorspace=fitz.csRGB, alpha=False)
    assert rgb.width > 6 and rgb.height > 6
    cor = rgb.pixel(rgb.width // 2, rgb.height // 2)
    assert rgb.samples == bytes(cor) * (rgb.width * rgb.height)
    return cor


def gerar(arquivo):
    rows = []
    with fitz.open(next((raiz / "folhas").glob("*Full*pdf"))) as full, fitz.open(
        next((raiz / "folhas").glob("*A4*pdf"))
    ) as a4:
        for nome in ids:
            x, y, u, v = centro(nome)
            assert ler(full, x, y) == ler(a4, u, v), nome
            rows.append([nome] + [f"{k:.2f}" for k in (x, y, u, v)])
    with arquivo.open("w", newline="", encoding="utf-8") as fp:
        w = csv.writer(fp, lineterminator="\n")
        w.writerow(["SAMPLE_ID", "x_full_mm", "y_full_mm", "x_a4_mm", "y_a4_mm"])
        w.writerows(rows)
    print(len(rows), "centros conferidos nas duas artes. Sem medições físicas.")


if __name__ == "__main__":
    gerar(Path(sys.argv[1]))
