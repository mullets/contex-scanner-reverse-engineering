"""Confere a leitura do marcador de uma prova física digitalizada. Use a área da direita, em 8 bits sem redimensionar, com a parte superior da folha à frente."""

from tarefa import Tarefa
from bateria import ler_kit, exigir
from PIL import Image
import numpy as np
import json, argparse, hashlib
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("worker", type=Path)
    p.add_argument(
        "imagem",
        type=Path,
        help="Recorte da janela direita ou do canto superior direito da folha refilada.",
    )
    p.add_argument(
        "--ppi",
        type=int,
        choices=[200, 300, 400, 600],
        required=True,
        help="Resolução real da digitalização",
    )
    p.add_argument(
        "--canto",
        action="store_true",
        help="Topo e direita da imagem coincidem com as duas bordas refiladas, sem margem. Inclua ao menos 235 mm de largura por 150 mm de altura.",
    )
    a = p.parse_args()
    _, _, ref = ler_kit(
        Path(__file__).resolve().parent / "entradas" / "CAMP_HD_Ultra_Full_Calibration_R04B.zip"
    )
    with Image.open(a.imagem) as im:
        exigir(
            im.mode in ["L", "RGB"] and im.format in ["TIFF", "PNG"],
            "Use TIFF ou PNG de 8 bits RGB ou cinza, sem canal alfa.",
        )
        w, h = round(8.4 * a.ppi), round(120 * a.ppi / 25.4)
        if a.canto:
            right = im.width - round(19.1 * a.ppi / 25.4)
            top = round(25 * a.ppi / 25.4)
            exigir(
                right >= w and top + h <= im.height,
                "Inclua o canto superior direito inteiro e a área pedida.",
            )
            im = im.crop((right - w, top, right, top + h))
        exigir(im.size == (w, h), f"Esperava uma janela de {w} x {h} px. Verifique --canto e --ppi.")
        raw = np.asarray(im.convert("L").resize((1680, 945), Image.Resampling.BOX))
    l = Tarefa(a.worker)

    def entrada(x, y, w, h, dpi):
        exigir(
            abs(x - 33.6) < 0.001
            and abs(w - 8.4) < 0.001
            and abs(y * 25.4 - 25) < 0.001
            and abs(h * 25.4 - 120) < 0.001
            and dpi == 200,
            "Janela imprevista",
        )
        return raw

    r = l.processar(entrada)
    dif = int(np.count_nonzero((l.amostras < r["limiar"]) != ref)) if r["leitura"] == 0 else None
    ok = (
        r["retorno"] == 0
        and r.get("parser") == 1
        and dif == 0
        and r["IT8"] == "R220702.it8"
        and r["batch"] == "180119"
    )
    print(
        json.dumps(
            dict(
                marcador_R04_exato=ok,
                modulos_divergentes=dif,
                arquivo_sha256=hashlib.sha256(a.imagem.read_bytes()).hexdigest(),
                resultado=r,
                limite="Teste local do recorte. A posição depende do corte. Escala, passagem no scanner, alinhamento e cor não avaliados.",
            ),
            ensure_ascii=False,
            indent=2,
        )
    )
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
