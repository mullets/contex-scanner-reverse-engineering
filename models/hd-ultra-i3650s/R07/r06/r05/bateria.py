"""Ensaios em memória de imagem. Não há comunicação com o equipamento. Execute com --help."""

import argparse, csv, hashlib, json, sys, zipfile
from pathlib import Path
from io import BytesIO
from collections import Counter
import pymupdf as fitz
from PIL import Image, ImageFilter
import numpy as np
from tarefa import Tarefa


def sha(b):
    return hashlib.sha256(b).hexdigest()


def exigir(b, msg):
    if not b:
        raise ValueError(msg)


def ler_kit(z):
    with zipfile.ZipFile(z) as ar:
        root = "HD_Ultra_R04/"
        b = ar.read(root + "CAMP_HD_Ultra_Full_Calibration_R04.pdf")
        c = ar.read(root + "inspecao/CAMP_HD_Ultra_Plotter_24_R04.pdf")
        r = ar.read(root + "dados/marcador.txt")
        it = ar.read(root + "R220702.it8")
    exigir(
        sha(b) == "37eafa3967f1198c122f700db954971c2f975f34601bbe4a6726921a5d7f1b70"
        and sha(c) == "5c7abaf3f333a1d8624aa0c84645af53ac9e972f46c580fb6f72280940411782",
        "Confira os PDFs do R04B",
    )
    exigir(
        sha(it) == "a00812548b8dacc2c76e07f77f16383dcc4398e84ea9640c8de602c35fca9163",
        "A tabela IT8 difere do original",
    )
    return b, c, np.array([[int(ch) for ch in s] for s in r.decode().split()], dtype=bool)


def raster(doc, x, y, w, h, dpi, span, plotter=False):
    # Centro da mídia e janela em polegadas. Rasterização supersample 3x e redução pela área.
    xx = x * 25.4 + (1105 - span * 25.4) / 2
    yy = y * 25.4
    W, H = round(w * dpi), round(h * dpi)
    rect = (xx, yy, xx + w * 25.4, yy + h * 25.4)
    if plotter:
        rect = (8.3 + rect[1], 1125 - rect[2], 8.3 + rect[3], 1125 - rect[0])
    pix = doc[0].get_pixmap(dpi=3 * dpi, clip=fitz.Rect(*rect) * (72 / 25.4), colorspace=fitz.csGRAY)
    box = [r * (3 * dpi / 25.4) for r in rect]
    im = Image.frombytes("L", (pix.width, pix.height), pix.samples)
    box = tuple(max(0, min(v - d, lim)) for v, d, lim in zip(box, (pix.x, pix.y) * 2, im.size * 2))
    im = im.resize((H, W) if plotter else (W, H), Image.Resampling.BOX, box=box)
    if plotter:
        im = im.transpose(Image.Transpose.ROTATE_270)
    return np.asarray(im)


def efeito(a, k, v):
    im = Image.fromarray(a)
    if k == "giro_graus":
        im = im.rotate(v, Image.Resampling.BICUBIC, fillcolor=255)
    if k == "desfoque_px":
        im = im.filter(ImageFilter.GaussianBlur(v))
    if k == "escala_pct":
        s = v / 100
        w, h = im.size
        im = im.transform(
            (w, h),
            Image.Transform.AFFINE,
            (1 / s, 0, w / 2 * (1 - 1 / s), 0, 1 / s, h / 2 * (1 - 1 / s)),
            Image.Resampling.BICUBIC,
            fillcolor=255,
        )
    if k == "ganho_px":
        im = im.filter((ImageFilter.MinFilter if v > 0 else ImageFilter.MaxFilter)(abs(v) * 2 + 1))
    if k == "deslocamento_mm":
        im = im.transform(
            im.size,
            Image.Transform.AFFINE,
            (1, 0, -v * 200 / 25.4, 0, 1, 0),
            Image.Resampling.BICUBIC,
            fillcolor=255,
        )
    if k == "tons":
        lo, hi = map(int, v.split("-"))
        return (
            np.rint((a.astype(float) - a.min()) / (int(a.max()) - int(a.min())) * (hi - lo) + lo)
            .clip(0, 255)
            .astype("u1")
        )
    if k == "ruido_sigma":
        return (
            np.rint(a.astype(float) + np.random.default_rng(220702).normal(0, v, a.shape))
            .clip(0, 255)
            .astype("u1")
        )
    if k == "controle":
        if v == "branco":
            return np.full_like(a, 255)
        if v == "preto":
            return np.full_like(a, 0)
        if v == "espelho":
            return a[:, ::-1].copy()
        if v == "giro_180":
            return a[::-1, ::-1].copy()
        if v == "negativo":
            return 255 - a
        b = a.copy()
        if v == "sem_barra_superior":
            b[305:340, :] = 255
        if v == "sem_barra_inferior":
            b[520:555, :] = 255
        if v == "sem_matriz":
            b[299:552, :] = 255
        return b
    return np.asarray(im)


def resumo(rows):
    return dict(
        casos=len(rows),
        sucesso_tarefa=sum(r["rc"] == 0 for r in rows),
        exatos=sum(r["exato"] for r in rows),
        aceitos_com_bits_diferentes=sum(r["rc"] == 0 and r["bits_errados"] != 0 for r in rows),
        codigos=dict(Counter(str(r["rc"] & 65535) for r in rows)),
    )


def main(dll, kit, out, orig=None):
    out.mkdir(exist_ok=True, parents=True)
    b, c, ref = ler_kit(kit)
    docs = [fitz.open(stream=a, filetype="pdf") for a in (b, c)]
    l = Tarefa(dll)
    reg = {}
    rs = []
    cache = {}

    def teste(grupo, valor, larg=50400):
        def fonte(x, y, w, h, dpi):
            key = (larg, grupo == "plotter", x, y, w, h, dpi)
            if key not in cache:
                cache[key] = raster(docs[int(key[1])], x, y, w, h, dpi, larg / 1200, key[1])
            if grupo == "referencia_600":
                ar = np.memmap(orig, dtype="u1", mode="r", shape=(13992, 26322))
                left = round((26322 - larg / 2) / 2 + x * 600)
                arr = ar[round(y * 600) : round((y + h) * 600), left : left + round(w * 600)]
                return np.asarray(
                    Image.fromarray(arr).resize((round(w * dpi), round(h * dpi)), Image.Resampling.BOX)
                )
            return efeito(cache[key], grupo, valor)

        r = l.processar(fonte, largura=larg)
        if grupo in ("nominal", "plotter", "largura_pol", "referencia_600"):
            reg[f"{grupo}_{valor}"] = r
        bits = int(np.count_nonzero((l.amostras < r["limiar"]) != ref)) if not r["leitura"] else None
        exato = (
            bits == 0
            and r["retorno"] == 0
            and r["parser"] == 1
            and r["IT8"] == "R220702.it8"
            and r["batch"] == "180119"
            and r["versao"] == 7
        )
        rs.append(
            dict(
                grupo=grupo,
                valor=valor,
                rc=r["retorno"],
                codigo_interno=r["retorno"] & 65535,
                limiar=r["limiar"],
                bits_errados=bits,
                parser=r.get("parser"),
                versao=r["versao"],
                it8=r["IT8"],
                batch=r["batch"],
                exato=int(exato),
            )
        )
        print(grupo, valor, rs[-1]["codigo_interno"], bits, flush=True)
        return r

    for g in ["nominal", "plotter"]:
        r = teste(g, "R04")
        exigir(
            rs[-1]["exato"] and r["prosseguiu"] and r["ppi"] == 200 and r["px"] == [1680, 945],
            g + " não confere",
        )
        if g == "nominal":
            np.savetxt(out / "amostras_200.csv", l.amostras, fmt="%d", delimiter=",")
            a = next(iter(cache.values()))
            for dpi in [200, 300]:
                im = raster(docs[0], *r["aquisicao_pol"], dpi, 42)
                data = l.ler(im, dpi)
                data["dif_bits"] = int(np.count_nonzero((l.amostras < data["limiar"]) != ref))
                reg["leitor_isolado_" + str(dpi)] = data
                exigir(data.get("parser") == 1 and data["dif_bits"] == 0, "Leitor avulso")
    if orig:
        teste("referencia_600", "digitalizacao")
    for span in (36, 37, 38, 40, 41, 42, 43):
        teste("largura_pol", span, round(span * 1200))
    for k, vs in [
        (
            "controle",
            [
                "branco",
                "preto",
                "sem_matriz",
                "sem_barra_superior",
                "sem_barra_inferior",
                "giro_180",
                "espelho",
                "negativo",
            ],
        ),
        ("giro_graus", [-5, -3, -2, -1, -0.5, -0.25, -0.1, 0.1, 0.25, 0.5, 1, 2, 3, 5]),
        ("escala_pct", [80, 85, 90, 95, 98, 99, 99.5, 100.5, 101, 102, 105, 110, 115, 120]),
        ("desfoque_px", [0.5, 1, 1.5, 2, 2.5, 3, 4, 5, 6, 8]),
        ("ruido_sigma", [2, 5, 10, 15, 20, 25, 30, 40, 60]),
        ("ganho_px", [-4, -3, -2, -1, 1, 2, 3, 4]),
        (
            "tons",
            [
                "10-240",
                "25-225",
                "45-185",
                "80-160",
                "100-140",
                "125-135",
                "185-215",
                "220-240",
                "25-45",
            ],
        ),
        (
            "deslocamento_mm",
            [-88, -84, -82, -80, -75, -70, -50, -25, -10, -5, -2, 2, 5, 10, 25, 50, 65, 68, 70, 72, 75],
        ),
    ]:
        for v in vs:
            teste(k, v)
    with (out / "ensaios.csv").open("w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=list(rs[0]))
        w.writeheader()
        w.writerows(rs)
    reg["grupos"] = {
        k: resumo([r for r in rs if r["grupo"] == k]) for k in dict.fromkeys(r["grupo"] for r in rs)
    }
    reg["total"] = resumo(rs)
    if orig:
        reg["sha256_referencia_cinza"] = sha(Path(orig).read_bytes())
    (out / "resultados.json").write_text(
        json.dumps(reg, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
    )
    print(reg["total"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("worker", type=Path)
    p.add_argument("r04b", type=Path)
    p.add_argument("saida", type=Path)
    p.add_argument("--cinza", type=Path, help="Opcional. Referência bruta 26322 × 13992, 1 byte/pixel.")
    a = p.parse_args()
    main(a.worker, a.r04b, a.saida, a.cinza)
