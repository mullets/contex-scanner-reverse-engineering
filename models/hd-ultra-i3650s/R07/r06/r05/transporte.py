"""Ensaio do marcador com origem de rotação na borda superior da folha e efeitos combinados."""

from bateria import ler_kit, exigir, raster
from tarefa import Tarefa
import numpy as np
import pymupdf as fitz
from PIL import Image, ImageFilter
from pathlib import Path
from itertools import product
import argparse, math, csv


def main(dll, kit, out):
    out.mkdir(exist_ok=True, parents=True)
    b, _, ref = ler_kit(kit)
    doc = fitz.open(stream=b, filetype="pdf")
    leitor = Tarefa(dll)

    def nominal(x, y, w, h, dpi):
        return raster(doc, x, y, w, h, dpi, 42)

    base = leitor.processar(nominal)
    exigir(base["retorno"] == 0, "Falha no controle inicial")
    x, y, w, h = base["aquisicao_pol"]
    dpi = base["ppi"]
    im = Image.fromarray(nominal(x, y, w, h, dpi))
    # A câmera está em x=33,6 polegadas, em relação à origem da faixa de 42.
    # Rotação em torno do meio da borda de entrada, com erro de posição somado depois.
    centro = np.array([(21 - x) * dpi, -y * dpi])
    registros = []

    def ensaiar(a, passo, dx, dy, dano):
        t = math.radians(a)
        mat = np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]]) / passo
        v = centro - mat @ (centro + np.array([dx, dy]) * dpi / 25.4)
        tf = np.column_stack((mat, v)).ravel()
        p = im.transform(im.size, Image.Transform.AFFINE, tf, Image.Resampling.BICUBIC, fillcolor=255)
        if dano:
            p = p.filter(ImageFilter.GaussianBlur(1.4))
            img = np.asarray(p, dtype=float)
            img = (img - img.min()) / (img.max() - img.min()) * 170 + 45
            img += np.random.default_rng(3650).normal(0.0, 8.0, img.shape)
            img = np.clip(np.rint(img), 0, 255).astype("u1")
        else:
            img = np.asarray(p)

        def imagem(xx, yy, ww, hh, dp):
            exigir([xx, yy, ww, hh, dp] == [x, y, w, h, dpi], "Outra janela solicitada")
            return img

        for bit in [1, 0]:
            r = leitor.processar(imagem, exigir_it8=bit)
            dif = (
                int(np.count_nonzero((leitor.amostras < r["limiar"]) != ref))
                if r["leitura"] == 0
                else None
            )
            ok = (
                r["retorno"] == 0
                and r["parser"] == 1
                and dif == 0
                and r["IT8"] == "R220702.it8"
                and r["batch"] == "180119"
            )
            registros.append(
                dict(
                    angulo_graus=a,
                    escala=passo,
                    x_mm=dx,
                    y_mm=dy,
                    efeitos=dano,
                    exige_it8=bit,
                    retorno=r["retorno"] & 65535,
                    erros=dif,
                    exato=int(ok),
                )
            )
            print(*registros[-1].values(), flush=True)

    ensaiar(0, 1, 0, 0, 0)
    for a, s, dx, dy in product([-0.5, 0, 0.5], [0.99, 1.0, 1.01], [-5, 5], [-2, 2]):
        ensaiar(a, s, dx, dy, 1)
    for a in [-4, -3, -2, 2, 3, 4]:
        ensaiar(a, 1, 0, 0, 1)
    with (out / "transporte.csv").open("w", newline="", encoding="utf8") as f:
        c = csv.DictWriter(f, fieldnames=registros[0].keys())
        c.writeheader()
        c.writerows(registros)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ["worker", "kit", "out"]:
        p.add_argument(name, type=Path)
    a = p.parse_args()
    main(a.worker, a.kit, a.out)
