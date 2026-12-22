"""Compara o alvo IT8 do PDF às referências R220702 e à digitalização da CAMP.

Uso a partir da pasta da revisão:
python testes/carta.py referencia.tif R220702.it8 folha.pdf --saida testes/carta.json

O TIFF deve ter o enquadramento original. Requer libtiff do sistema e as
dependências da revisão. A leitura sequencial mantém somente a área da carta.
Não trata os valores RGB da digitalização como medições colorimétricas.
"""
import argparse
import ctypes as ct
from ctypes.util import find_library
from hashlib import sha256
import json
import os
from pathlib import Path
import re

import numpy as np
from PIL import Image
import pymupdf
from scipy.ndimage import gaussian_filter1d
from scipy.stats import spearmanr

# Janela em pixels da digitalização, iniciada num limite de faixa do TIFF.
X0, Y0, X1, Y1 = 900, 1280, 4900, 4100
PPM = 600 / 25.4
IDS = [f'{r}{c}' for r in 'ABCDEFGHIJKL' for c in range(1, 23)] + [f'GS{i}' for i in range(24)]
GRID = np.array([[1, c + .5, r + .5] for r in range(12) for c in range(22)] +
                [[1, c - .5, 14.+.25/6.5] for c in range(24)])


def exigir(valor, erro):
    if not valor:
        raise ValueError(erro)


def ler_tiff(src):
    limite = Image.MAX_IMAGE_PIXELS
    try:
        Image.MAX_IMAGE_PIXELS = 26322 * 13992
        with Image.open(src) as foto:
            tags = foto.tag_v2
            exigir(foto.format == 'TIFF' and foto.size == (26322, 13992) and
                   foto.mode == 'RGB' and tuple(tags[258]) == (8, 8, 8) and
                   tags.get(284, 1) == 1 and tags[278] == 16 and tags[262] == 2 and
                   tuple(foto.info.get('dpi', ())) == (600, 600), 'TIFF incompatível com a referência')
            icc = 34675 in tags
    finally:
        Image.MAX_IMAGE_PIXELS = limite
    nome = find_library('tiff')
    exigir(nome, 'Instale a biblioteca compartilhada libtiff')
    t = ct.CDLL(nome)
    t.TIFFOpen.argtypes, t.TIFFOpen.restype = [ct.c_char_p, ct.c_char_p], ct.c_void_p
    t.TIFFClose.argtypes, t.TIFFClose.restype = [ct.c_void_p], None
    t.TIFFReadScanline.argtypes = [ct.c_void_p, ct.c_void_p, ct.c_uint32, ct.c_uint16]
    t.TIFFReadScanline.restype = ct.c_int
    t.TIFFScanlineSize.argtypes, t.TIFFScanlineSize.restype = [ct.c_void_p], ct.c_ssize_t
    img = t.TIFFOpen(os.fsencode(src), b'r')
    exigir(img, 'Falha ao abrir TIFF')
    try:
        linha = np.empty((26322, 3), np.uint8)
        exigir(t.TIFFScanlineSize(img) == linha.nbytes, 'Tamanho de linha inesperado')
        roi = np.empty((Y1 - Y0, X1 - X0, 3), np.uint8)
        for y in range(Y0, Y1):
            exigir(t.TIFFReadScanline(img, linha.ctypes.data, y, 0) == 1, f'Linha {y} ilegível')
            roi[y - Y0] = linha[X0:X1]
        return roi, icc
    finally:
        t.TIFFClose(img)


def ajustar(a, n, linhas, x0, y0):
    """Acha mudanças RGB fortes perto das divisões e ajusta uma reta por eixo."""
    pontos = []
    for j in range(linhas):
        y = round(y0 + (j + .5) * 6.5 * PPM)
        faixa = a[y - 30:y + 30].mean(0)
        for i in range(n + 1):
            x = round(x0 + i * 6.5 * PPM)
            perfil = gaussian_filter1d(faixa[x - 39:x + 39], 1.7, axis=0)
            grad = np.linalg.norm(np.diff(perfil, axis=0), axis=1)
            k = np.argmax(grad)
            if grad[k] < 4 or not 6 <= k < 71:
                continue
            amostra = np.arange(k - 4, k + 5)
            centro = np.average(amostra, weights=grad[amostra]) + x - 38
            pontos.append((1, i, j + .5, centro))
    exigir(len(pontos) >= 120, 'Poucas bordas de alto contraste para localizar a carta')
    dados = np.array(pontos)
    ok = np.ones(len(dados), bool)
    for corte in [9., 5., 3., 3.]:
        beta = np.linalg.lstsq(dados[ok, :3], dados[ok, -1], rcond=None)[0]
        residuo = dados[:, :3] @ beta - dados[:, -1]
        ok = np.abs(residuo) < corte
        exigir(ok.sum() >= 100, 'Ajuste da grade instável')
    return beta, dict(bordas=int(ok.sum()), passo_mm=round(float(beta[1] / PPM), 5),
                      rms_mm=round(float(np.sqrt(np.mean(residuo[ok] ** 2)) / PPM), 5))


def ler_it8(it8):
    raw = it8.read_bytes()
    exigir(sha256(raw).hexdigest() == 'a00812548b8dacc2c76e07f77f16383dcc4398e84ea9640c8de602c35fca9163',
           'O teste requer o R220702.it8 original')
    linhas = raw.decode('ascii').splitlines()
    registros = linhas[linhas.index('BEGIN_DATA')+1:linhas.index('END_DATA')]
    lab = {r[0]: list(map(float, r[4:7])) for r in map(str.split, registros) if r}
    exigir(set(lab) == set(IDS), 'IDs inesperados')
    return lab


def ler_pdf(pdf, lab):
    """Lê a sequência espacial e confere a cor de cada retângulo contra o IT8."""
    with pymupdf.open(pdf) as doc:
        pg = doc[0]
        blocos = re.findall(r'%CAMP_(\w+)\s+/Lab8 cs ([0-9. -]+) scn\s+([0-9. -]+) re f',
                            pg.read_contents().decode('latin1'))
        alvos = {k: (list(map(float, v.split())), list(map(float, p.split())))
                 for k, v, p in blocos if k not in ('W', 'B')}
        exigir(len(blocos) == 290 and set(alvos) == set(IDS), 'Amostra ausente ou duplicada')
        pontos = []
        for tag in IDS:
            valores, (x, y, w, h) = alvos[tag]
            exigir(valores == lab[tag], f'Lab incorreto em {tag}')
            pontos.append([x + w/2, 593 - y - h/2])
        pontos = np.array(pontos)
        esperado = np.array([51.75, 69.75]) + GRID[:, 1:] * 6.5
        exigir(np.max(abs(pontos - esperado)) < .001, 'Deslocamento ou troca de posição no PDF')
        pix = pg.get_pixmap(dpi=150, clip=pymupdf.Rect(40, 65, 210, 180) * (72 / 25.4),
                            colorspace=pymupdf.csRGB, alpha=False)
        tabela = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3)
        xs, ys = (pontos * 150 / 25.4 - [pix.x, pix.y]).astype(int).T
        return pontos, tabela[ys, xs].astype(float)


def orientacoes(foto, prova):
    a = foto[:264].reshape(12, 22, 3)
    b = prova[:264].reshape(12, 22, 3)
    testes = {'direta': (a, b), 'espelho_horizontal': (a, b[:, ::-1]),
              'espelho_vertical': (a, b[::-1]), 'giro_180': (a, b[::-1, ::-1]),
              'coluna_menos_1': (a[:, 1:], b[:, :-1]), 'coluna_mais_1': (a[:, :-1], b[:, 1:]),
              'linha_menos_1': (a[1:], b[:-1]), 'linha_mais_1': (a[:-1], b[1:])}
    # Cada coeficiente é a média das três correlações de postos, sem ajuste de cor.
    def rho(x, y):
        return float(np.mean([spearmanr(x[..., i].ravel(), y[..., i].ravel()).statistic
                              for i in range(3)]))
    escores = {k: round(rho(x, y), 5) for k, (x, y) in testes.items()}
    exigir(escores['direta'] > .90 and all(escores['direta'] > v for k, v in escores.items()
           if k != 'direta'), 'Ordem da carta não confirmada')
    return escores


def comparar(tiff, it8, pdf):
    lab = ler_it8(it8)
    pos, prova = ler_pdf(pdf, lab)
    img, icc = ler_tiff(tiff)
    x0, y0 = 51.75 * PPM - X0, 69.75 * PPM - Y0
    x, dx = ajustar(img, 22, 12, x0, y0)
    y, dy = ajustar(img.transpose(1, 0, 2), 12, 22, y0, x0)
    # Prolonga o ajuste da matriz colorida aos centros GS. A posição desses
    # centros é prevista pela geometria, mesmo onde sombras já são indistintas.
    estimados = GRID @ np.stack((x, y[[0, 2, 1]])).T
    desvio = np.abs((estimados + [X0, Y0]) / PPM - pos).max(axis=0)
    exigir(np.max(desvio) + 35 / PPM < 3.25, 'A janela nominal não cabe na célula prevista')
    recortes = np.stack([img[b-35:b+35, a-35:a+35] for a, b in np.rint(estimados).astype(int)])
    foto = np.median(recortes, axis=(1, 2))
    cinzas = foto[-24:]
    exigir(np.all(np.diff([lab[f'GS{i}'][0] for i in range(24)]) < 0), 'Inversão de L* nominal')
    exigir(np.all(np.diff(prova[-24:].mean(1)) < 0), 'Inversão ou empate de cinzas renderizados')
    exigir(np.all(np.diff(cinzas.mean(1)) <= 0) and cinzas[0].mean() > cinzas[-1].mean(),
           'GS fora de ordem no TIFF')
    def contar(a):
        return int(a.sum())
    return {
        'escopo': 'Comparação digital de ordem e posição. Não mede Lab nem Delta E da impressão.',
        'pdf': dict(ids_e_lab_exatos=len(IDS), centros_verificados=len(pos), ppi_render=150,
                    cinzas_estritamente_decrescentes=24, mupdf=pymupdf.VersionFitz),
        'grade_tiff': dict(x=dx, y=dy, desvio_maximo_bruto_por_eixo_mm=np.round(desvio, 4).tolist(),
                           area_central_px=[70, 70], centros_estimados=288, centros_gs_extrapolados=24),
        'orientacao_264_campos_spearman_medio_rgb': orientacoes(foto, prova),
        'tiff': dict(perfil_icc=icc, mediana_com_algum_canal_zero=contar((foto == 0).any(1)),
                     mediana_com_algum_canal_255=contar((foto == 255).any(1)),
                     mediana_com_tres_canais_zero=contar((foto == 0).all(1)),
                     cinzas_distintos_por_mediana=len(np.unique(cinzas, axis=0)),
                     cinzas_com_mediana_preta=[f'GS{i}' for i, c in enumerate(cinzas) if not c.any()]),
        'limite': 'A correlação avalia a ordem global. Células com RGB igual não são diferenciáveis pelo TIFF.'
    }


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ('tiff', 'it8', 'pdf'):
        cli.add_argument(arg, type=Path)
    cli.add_argument('--saida', type=Path)
    args = cli.parse_args()
    resultado = comparar(args.tiff, args.it8, args.pdf)
    texto = json.dumps(resultado, ensure_ascii=False, indent=2, allow_nan=False)
    if args.saida:
        args.saida.write_text(texto + '\n', encoding='utf-8')
    print(texto)
