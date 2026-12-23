#!/usr/bin/env python3
"""Ensaio de duas matrizes de folhas 6779G014. Não conecta ao equipamento."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import urllib.request

import fitz
import numpy as np
from PIL import Image

FONTES = {
    "pdf": (
        "https://raw.githubusercontent.com/mullets/contex-scanner-reverse-engineering/e2439f94460ae458dd55d608fe670bf3ecb88823/models/hd-ultra-i3650s/R04/CAMP_HD_Ultra_Full_Calibration_R04.pdf",
        "37eafa3967f1198c122f700db954971c2f975f34601bbe4a6726921a5d7f1b70",
    ),
    "jpg": (
        "https://raw.githubusercontent.com/Axotopia/contex_scanner_open/9ecc5b402099dbbd6429aded382bf60083fe8d9f/docs/images/calibration_sheet.jpg",
        "8d940cf14823fd247229aff9974b5a96f6a8c53a5393e4861957a0436593506d",
    ),
}


def obter(tipo, caminho):
    url, esperado = FONTES[tipo]
    if caminho:
        dados = Path(caminho).read_bytes()
    else:
        with urllib.request.urlopen(url, timeout=45) as resposta:
            dados = resposta.read(4_000_000)
    if hashlib.sha256(dados).hexdigest() != esperado:
        raise ValueError("O arquivo não é o mesmo da referência " + tipo)
    return dados


def raster_pdf(dados):
    # Recorte da página em 254 ppi. O cálculo desconta a origem inteira do raster.
    with fitz.open(stream=dados, filetype="pdf") as pdf:
        caixa = fitz.Rect(*(v * 72 / 25.4 for v in [955, 64, 1016, 95]))
        pix = pdf[0].get_pixmap(clip=caixa, dpi=254, colorspace=fitz.csGRAY, alpha=False)
        return (
            np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width),
            (9555 - pix.x, 645 - pix.y, 10155 - pix.x, 945 - pix.y),
        )


def ler(img, caixa):
    # Média de intensidade ponderada pela interseção com os 46% centrais de cada eixo.
    x0, y0, x1, y1 = caixa

    def pesos(a, b, n, tamanho):
        passo = (b - a) / n
        c = a + passo * (np.arange(n)[:, None] + 0.5)
        u = np.arange(tamanho)
        z = (np.minimum(u + 1, c + 0.23 * passo) - np.maximum(u, c - 0.23 * passo)).clip(min=0)
        return z / z.sum(axis=1, keepdims=True)

    y, x = int(y0), int(x0)
    matriz = img[y : int(np.ceil(y1)), x : int(np.ceil(x1))]
    py = pesos(y0 - y, y1 - y, 20, matriz.shape[0])
    px = pesos(x0 - x, x1 - x, 40, matriz.shape[1])
    a = py @ matriz @ px.T
    # A primeira barra e a linha de dados imediatamente antes da última barra
    # são usadas como referências de escuro e claro nestas duas amostras.
    t = (np.median(a[0]) + np.median(a[-3])) / 2
    b = a < t
    if not np.all(b[[0, 1, 18, 19]]) or not np.any(~b):
        raise ValueError("Barras ou contraste inconsistentes")
    return b, dict(
        caixa_px=list(caixa),
        corte=round(float(t), 2),
        max_preto=round(float(a[b].max()), 2),
        min_branco=round(float(a[~b].min()), 2),
    )


def descrever(b):
    def numero(linha):
        return int("".join("1" if v else "0" for v in linha), 2)

    pares = [[numero(linha[i : i + 16]) for i in (0, 20)] for linha in b[2:18]]
    esquerda, direita = zip(*pares)
    validos = sum(
        numero(linha[i + 16 : i + 20]) == max(0, int(linha[i : i + 16].sum()) - 1)
        for i in (0, 20)
        for linha in b[2:18]
    )
    contagens = [v.bit_count() for v in esquerda[:7]]
    return dict(
        versao=esquerda[0],
        referencia_it8="".join(map(chr, direita[:8])).strip(),
        batch=b"".join(v.to_bytes(2, "big") for v in esquerda[8:11]).decode("ascii"),
        palavras_esquerda_hex=[f"{v:04X}" for v in esquerda],
        palavras_direita_hex=[f"{v:04X}" for v in direita],
        pretos=int(b.sum()),
        controles_validos_em_32=validos,
        contagens_dos_sete_campos=contagens,
        soma=sum(contagens),
        oitavo_campo=esquerda[7],
        soma_igual_ao_oitavo_campo=sum(contagens) == esquerda[7],
    )


def regua(imagem):
    # Vista corrigida do mesmo JPEG. Estimativa em relação à régua, sem
    # compensação da inclinação residual ou da costura entre as câmeras.
    a = imagem[:, 1728:].astype(float)
    x = np.arange(a.shape[1]) + 0.5
    intensidade = a[[782, 788]].mean(0)
    peso = (245 - intensidade).clip(min=0)
    mm = np.arange(20, 1071, 10)
    passo, origem = 1.6085, 2.5
    for _ in range(3):
        t = np.array([np.average(x, weights=peso * (np.abs(x - u) < 3)) for u in passo * mm + origem])
        passo, origem = np.polyfit(mm, t, 1)
    erros = t - (passo * mm + origem)
    q = a[150:154].mean(0)
    idx = np.where((x > 1480) & (x < 1670) & (q < 160))[0]
    limites = []
    for borda in (idx[0], idx[-1] + 1):
        janela = np.abs(x - borda) < 4.5
        px = np.average(x[janela][:-1] + 0.5, weights=np.abs(np.diff(q[janela])))
        limites.append(float((px - origem) / passo))
    return dict(
        marcas=len(t),
        px_por_mm=round(float(passo), 6),
        residuo_rms_px=round(float(np.sqrt(np.mean(erros**2))), 3),
        barra_superior_externa_x_mm=[round(z, 1) for z in limites],
        barra_superior_pdf_x_mm=[955.5, 1015.5],
        diferenca_x_inicio_mm=round(limites[0] - 955.5, 1),
    )


def executar(pdf, jpg):
    with Image.open(io.BytesIO(jpg)) as foto:
        imagem = np.asarray(foto.convert("L"))
    camp, m0 = ler(*raster_pdf(pdf))
    antes, m1 = ler(imagem, (1526.5, 149.6, 1622.9, 197.9))
    depois, m2 = ler(imagem, (3254.2, 149.6, 3350.6, 197.9))
    a, b = descrever(camp), descrever(antes)
    verificacoes = [
        np.array_equal(antes, depois),
        a["referencia_it8"] == "R220702",
        b["referencia_it8"] == "R170829",
        a["controles_validos_em_32"] == b["controles_validos_em_32"] == 32,
        a["soma"] == 41,
        b["soma"] == 40,
        a["oitavo_campo"] == b["oitavo_campo"] == 41,
        np.count_nonzero(antes != camp) == 62,
    ]
    if not all(verificacoes):
        raise ValueError(
            "A leitura divergiu da série registrada. Examine as versões dos programas e os recortes."
        )
    return dict(
        fontes={k: dict(url=v[0], sha256=v[1]) for k, v in FONTES.items()},
        r04=a,
        amostra_externa=b,
        diferencas_entre_vistas=int(np.count_nonzero(antes != depois)),
        diferencas_entre_lotes=int(np.count_nonzero(antes != camp)),
        amostragem=dict(pdf=m0, jpg_antes=m1, jpg_depois=m2),
        geometria_exploratoria=regua(imagem),
        conclusao="A igualdade da soma com a oitava palavra falha em R170829. A função desse campo continua em aberto.",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pdf", help="PDF R04 original")
    p.add_argument("--jpg", help="JPEG de referência do Open.NEXT")
    p.add_argument("--baixar", action="store_true", help="Obter da internet apenas as entradas ausentes")
    args = p.parse_args()
    if not args.baixar and not (args.pdf and args.jpg):
        p.error("Forneça --pdf e --jpg ou use --baixar.")
    resposta = executar(obter("pdf", args.pdf), obter("jpg", args.jpg))
    print(json.dumps(resposta, indent=2, ensure_ascii=False))
