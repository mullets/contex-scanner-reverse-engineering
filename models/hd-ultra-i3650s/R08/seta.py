"""R08. Seta vetorial no centro da borda de entrada do Full R07."""

from pathlib import Path
from hashlib import sha256
import argparse
import json
import sys
import pymupdf as fitz

root = Path(__file__).resolve().parent
anterior = root.parent / "R07"
origem = anterior / "folhas" / "CAMP_HD_Ultra_Full_Calibration_R07.pdf"
nome = origem.name.replace("R07", "R08")
mm = 72 / 25.4
# Coordenadas em mm com origem inferior esquerda. Ponta a 3 mm da borda de entrada.
seta = (
    b"q 0 0 0 1 k n 552.5 590 m 563.5 579 l 556.25 579 l "
    b"556.25 571 l 548.75 571 l 548.75 579 l 541.5 579 l h f Q\n"
)
inicio = b"0 0 0 1 k\nBT 1 0 0 1 12.5 572.3 Tm"


def gerar(destino):
    with fitz.open(origem) as doc:
        page = doc[0]
        (idx,) = page.get_contents()
        fluxo = doc.xref_stream(idx)
        assert fluxo.count(inicio) == fluxo.count(b"R07") == 1
        doc.update_stream(idx, fluxo.replace(inicio, seta + inicio).replace(b"R07", b"R08"))
        doc.set_metadata(
            {
                **doc.metadata,
                "title": "CAMP HD Ultra i3650s | Full Calibration R08",
                "subject": "Prova experimental, escala 1:1. Seta de entrada central. Validação física pendente.",
            }
        )
        doc.save(destino, garbage=3, deflate=True)


def conferir(destino, dll=None):
    with fitz.open(origem) as a, fitz.open(destino) as b:
        assert len(b) == 1 and a[0].rect == b[0].rect
        assert max(abs(b[0].rect.width / mm - 1105), abs(b[0].rect.height / mm - 593)) < 0.001
        assert b[0].read_contents().replace(seta, b"").replace(b"R08", b"R07") == a[0].read_contents()
        assert b[0].get_text().replace("R08", "R07") == a[0].get_text()
        dados = dict(
            pdf=nome,
            mm=[1105, 593],
            paginas=len(b),
            centro_mm=552.5,
            largura_seta_mm=22,
            altura_seta_mm=19,
            sha256_origem=sha256(origem.read_bytes()).hexdigest(),
            sha256_pdf=sha256(destino.read_bytes()).hexdigest(),
        )
        import numpy as np

        def recorte(doc, box, dpi=600):
            pix = doc[0].get_pixmap(dpi=dpi, clip=fitz.Rect(*box) * mm, colorspace=fitz.csGRAY)
            return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)

        x0 = 531
        arr = recorte(b, [x0, 0, 574, 25])
        y, x = np.where(arr < 128)
        assert abs((x.mean() + int(x0 * 600 / 25.4) + 0.5) * 25.4 / 600 - 552.5) < 0.06
        assert abs((y.min() + 0.5) * 25.4 / 600 - 3) < 0.06
        assert (arr[y.min() + 5] < 128).sum() < (arr[y.min() + 180] < 128).sum()
        # Se comparam as áreas funcionais completas em fatias, limitando a memória.
        h = sha256()
        for t in range(25, 593, 20):
            caixa = [0, t, 1105, min(593, t + 20)]
            aa, bb = recorte(a, caixa), recorte(b, caixa)
            assert np.array_equal(aa, bb)
            h.update(bb)
        dados["regiao_inalterada_y_mm"] = [25, 593]
        dados["sha256_fatias_cinza_600ppi"] = h.hexdigest()
        if dll:
            sys.path.insert(0, str(anterior / "r06" / "r05"))
            from bateria import Tarefa, ler_kit, raster

            _, _, ref = ler_kit(next((anterior / "r06" / "r05" / "entradas").glob("*R04B.zip")))
            m = Tarefa(dll)
            v = m.processar(lambda x, y, w, h, dpi: raster(b, x, y, w, h, dpi, 42))
            erros = int(np.count_nonzero((m.amostras < v["limiar"]) != ref))
            assert v["retorno"] == 0 and v["IT8"] == "R220702.it8" and erros == 0
            dados["marcador_emulado"] = dict(
                retorno=v["retorno"], it8=v["IT8"], modulos=int(ref.size), erros=erros
            )
        return dados


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--gerar", type=Path, help="Nova pasta para gerar o PDF, a prévia e o registro")
    p.add_argument("--dll", type=Path, help="Opcional. Worker 5.7.4 x86 para ler o código")
    args = p.parse_args()
    destino = (args.gerar or root) / nome
    if args.gerar:
        args.gerar.mkdir(exist_ok=False, parents=True)
        gerar(destino)
    dados = conferir(destino, args.dll)
    print(json.dumps(dados, indent=2))
    if args.gerar:
        (args.gerar / "conferencia.json").write_text(json.dumps(dados, indent=2) + "\n")
        with fitz.open(destino) as d:
            d[0].get_pixmap(matrix=fitz.Matrix(0.68, 0.68)).save(
                args.gerar / "CAMP_HD_Ultra_Folha_R08.png"
            )
