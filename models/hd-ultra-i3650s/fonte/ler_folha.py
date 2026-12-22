#!/usr/bin/env python3
"""Leitura experimental do marcador da folha Contex HD Ultra, lote R220702.

Instalação
    python -m pip install Pillow numpy

Exemplos
    python ler_folha.py marcador_recortado.tif
    python ler_folha.py referencia.tif --folha-600
    python ler_folha.py geral.webp --roi 1247.39 77.63 1319.20 113.39

Use a primeira página de um TIFF ou uma imagem com o marcador na orientação
da folha fotografada pela CAMP. Delimite a região pelas bordas externas das
duas barras pretas, sem incluir a margem, a legenda ou os números abaixo.
A primeira barra fica acima dos dados. Use uma imagem plana, de frente e
com as barras horizontais. O programa não corrige inclinação nem perspectiva.
As coordenadas da região se referem à matriz de pixels do arquivo, sem rotação
EXIF. A origem (0, 0) é o canto superior esquerdo. As bordas direita e inferior
são exclusivas. A região da imagem inteira é (0, 0, largura, altura).

A opção --folha-600 usa a região da digitalização de referência da CAMP
de 26.322 × 13.992 pixels. Use apenas com o TIFF conhecido e com memória
suficiente para abrir a imagem inteira. Para outra prova, prefira o recorte.

O programa só lê a imagem e o padrão de referência. Não acessa o scanner,
não altera a calibração e não executa o WIDEsystem. A concordância dos bits
não comprova a aceitação pelo programa da Contex, a escala física da folha
ou a fidelidade colorimétrica da impressão.

Saídas de processo
    0   Correspondência com a matriz de referência e controles internos.
    1   Diferenças de módulos ou inconsistências de leitura.
    2   Imagem, argumentos, contraste ou referência inválidos.
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image


COLUNAS, LINHAS = 40, 20
BARRAS = [0, 1, 18, 19]
REFERENCIA = Path(__file__).resolve().parents[1] / "dados" / "marcador.txt"


def matriz_referencia(caminho):
    linhas = caminho.read_text(encoding="utf-8-sig").splitlines()
    if len(linhas) != LINHAS or any(
        len(s) != COLUNAS or set(s) - {"0", "1"} for s in linhas
    ):
        raise ValueError("A referência deve ter 20 linhas de 40 valores 0 ou 1.")
    return np.array([[c == "1" for c in s] for s in linhas])


def pesos(inicio, fim, quantidade, pixels):
    # Integra o centro de cada célula. Os pixels têm área unitária.
    passo = (fim - inicio) / quantidade
    centros = inicio + (np.arange(quantidade)[:, None] + 0.5) * passo
    indice = np.arange(pixels)[None, :]
    esquerda = np.maximum(indice, centros - 0.23 * passo)
    direita = np.minimum(indice + 1, centros + 0.23 * passo)
    area = np.maximum(0, direita - esquerda)
    return area / area.sum(axis=1, keepdims=True)


def amostrar(caminho, roi):
    with Image.open(caminho) as foto:
        x0, y0, x1, y1 = roi if roi is not None else (0, 0, *foto.size)
        if not (0 <= x0 < x1 <= foto.width and 0 <= y0 < y1 <= foto.height):
            raise ValueError("Região inválida ou fora da imagem.")
        dx, dy = (x1 - x0) / COLUNAS, (y1 - y0) / LINHAS
        if min(dx, dy) < 1:
            raise ValueError("Menos de um pixel por módulo. Use resolução maior.")
        # O Pillow pode carregar a página inteira antes de selecionar a região.
        # Não há redimensionamento nem gravação da imagem.
        a, b = int(x0), int(y0)
        c, d = int(np.ceil(x1)), int(np.ceil(y1))
        regiao = foto.crop((a, b, c, d))
        if regiao.mode.startswith("I;16"):
            cinza = np.asarray(regiao, dtype=np.float64) / 257.0
        elif regiao.mode in ("I", "F"):
            raise ValueError("Use tons de cinza de 8 ou 16 bits, ou RGB.")
        else:
            if "A" in regiao.getbands() or "transparency" in regiao.info:
                rgba = regiao.convert("RGBA")
                branco = Image.new("RGBA", rgba.size, "white")
                regiao = Image.alpha_composite(branco, rgba)
            cinza = np.asarray(regiao.convert("L"), dtype=np.float64)
    px = pesos(x0 - a, x1 - a, COLUNAS, c - a)
    py = pesos(y0 - b, y1 - b, LINHAS, d - b)
    return py @ cinza @ px.T, dx, dy


def inteiro(bits):
    return int("".join("1" if bit else "0" for bit in bits), 2)


def ler_campos(bits):
    palavras = []
    erros = []
    for i in range(2, 18):
        valores = []
        for j in (0, 20):
            dados, controle = bits[i, j:j+16], bits[i, j+16:j+20]
            valores.append(inteiro(dados))
            # Regra inferida da foto. Uma palavra nula tem controle nulo.
            esperado = max(0, int(dados.sum()) - 1)
            if inteiro(controle) != esperado:
                erros.append((i + 1, "esquerda" if j == 0 else "direita"))
        palavras.append(valores)
    esq, direita = zip(*palavras)
    lote = "".join(chr(v) if 32 <= v <= 126 else "?" for v in direita[:8])
    bloco = b"".join(v.to_bytes(2, "big") for v in esq[8:11])
    # A legenda é uma leitura independente da matriz no TIFF de 600 ppi.
    # Se os valores forem arredondados a uma casa, 115/255 explica o
    # módulo 0,5 impresso em W a*. 115/256 daria 0,4. A escala exata do
    # software e o critério de arredondamento do fabricante são desconhecidos.
    def lab_hipotese(v):
        return (-1 if v & 0x8000 else 1) * (((v >> 8) & 127) + (v & 255) / 255)
    lab = [lab_hipotese(v) for v in esq[1:7]]
    w, b = [":".join(f"{v:.1f}" for v in grupo) for grupo in (lab[:3], lab[3:])]
    batch = bloco.decode("ascii", errors="replace")
    identificacao = f"Ver {esq[0]} {lote.rstrip()} Batch:{batch}"
    descritor = f"W: {w}  B: {b}"
    legenda = ("Ver 7 R220702 Batch:180119", "W: 95.4:-0.5:2.3  B: 24.0:-0.0:-0.8")
    confere = (identificacao, descritor) == legenda
    print("Palavras à esquerda, hex     ", " ".join(f"{v:04X}" for v in esq))
    print("Palavras à direita, hex      ", " ".join(f"{v:04X}" for v in direita))
    print("Versão, lote IT8 e Batch     ", identificacao)
    print("W e B estimados              ", descritor)
    print("Legenda lida no TIFF da CAMP ", *legenda, sep="  ")
    print("Concordância com a legenda   ", "sim" if confere else "não")
    print("Campo adicional em hexadecimal", f"0x{esq[7]:04X}")
    print("Batch, leitura ASCII          ", repr(bloco))
    print("Lab do branco, hipótese       ", " ".join(f"{v:+.3f}" for v in lab[:3]))
    print("Lab do preto, hipótese        ", " ".join(f"{v:+.3f}" for v in lab[3:]))
    print("Erros de controle inferido    ", f"{len(erros)} de 32 meias linhas")
    for linha, lado in erros:
        print(f"  Linha {linha}, metade {lado}")
    return len(erros)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("imagem", type=Path, help="Imagem da prova ou do marcador")
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--folha-600", action="store_true",
                       help="Usar a região do TIFF original da CAMP de 26.322 × 13.992 px")
    grupo.add_argument("--roi", type=float, nargs=4, metavar=("X0", "Y0", "X1", "Y1"),
                        help="Bordas externas do marcador, em pixels")
    parser.add_argument("--limiar", type=float, help="Corte em 0–255. Padrão automático")
    parser.add_argument("--matriz", action="store_true", help="Exibir os 800 módulos")
    args = parser.parse_args()
    print("CAMP • Leitura experimental independente do WIDEsystem")
    print("A conversão Lab é uma hipótese. A leitura não valida as cores nem o scanner.")
    try:
        referencia = matriz_referencia(REFERENCIA)
        if args.folha_600:
            # Exceção limitada ao tamanho do TIFF conhecido. Restaura o
            # limite do Pillow mesmo que o arquivo esteja corrompido.
            limite = Image.MAX_IMAGE_PIXELS
            try:
                Image.MAX_IMAGE_PIXELS = 26322 * 13992
                with Image.open(args.imagem) as foto:
                    if foto.size != (26322, 13992) or foto.format != "TIFF":
                        parser.error("A opção --folha-600 requer o TIFF de 26.322 × 13.992 px.")
                amostras, dx, dy = amostrar(args.imagem, (22622, 1527, 24041, 2235))
            finally:
                Image.MAX_IMAGE_PIXELS = limite
        else:
            amostras, dx, dy = amostrar(args.imagem, args.roi)
    except (ValueError, OSError, Image.DecompressionBombError) as exc:
        parser.error(str(exc))

    # Para este modelo de matriz, as cinco linhas anteriores à barra inferior
    # são claras na foto. Os níveis servem para segmentar os bits, não para Lab.
    preto = float(np.median(amostras[BARRAS]))
    branco = float(np.median(amostras[13:18]))
    if branco - preto < 20:
        parser.error("Contraste insuficiente. Confira o recorte, a orientação e a luz.")
    t = (preto + branco) / 2 if args.limiar is None else args.limiar
    if not preto < t < branco:
        parser.error(f"O limiar deve estar entre os níveis {preto:.1f} e {branco:.1f}.")
    bits = amostras < t
    duvidosos = int(np.sum(np.abs(amostras - t) <= (branco - preto) * 0.1))
    divergencias = np.argwhere(bits != referencia)
    falhas_barras = int((~bits[BARRAS]).sum())
    print("Passo horizontal e vertical  ", f"{dx:.3f} × {dy:.3f} px por módulo")
    if abs(dx / dy - 1) > 0.05:
        print("Aviso de proporção. Confira a perspectiva e os limites da região.")
    print("Escuros, claros e limiar      ", f"{preto:.2f}   {branco:.2f}   {t:.2f}")
    print("Módulos pretos e brancos      ", int(bits.sum()), int((~bits).sum()))
    print("Módulos a até 10% do corte    ", duvidosos, "(fração do contraste)")
    print("Falhas nas barras externas    ", f"{falhas_barras} de 160")
    erros = ler_campos(bits)
    print("Diferenças de marcador.txt    ", f"{len(divergencias)} de 800")
    for i, j in divergencias[:20]:
        print(f"  Linha {i+1}, coluna {j+1}, lido {int(bits[i,j])}, esperado {int(referencia[i,j])}")
    if len(divergencias) > 20:
        print("Apenas as primeiras 20 diferenças foram listadas. Use --matriz para ver todas.")
    if args.matriz:
        print("Matriz lida. O valor 1 indica preto.")
        for linha in bits:
            print("".join("1" if v else "0" for v in linha))
    return int(bool(len(divergencias) or falhas_barras or erros))


if __name__ == "__main__":
    raise SystemExit(main())
