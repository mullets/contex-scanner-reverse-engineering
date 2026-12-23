"""Ensaia os dois modos de entrada de prova.py com amostras em orientação normal e espelhada."""

import argparse, subprocess, tempfile, sys, json
from pathlib import Path
from PIL import Image
import pymupdf as fitz
from bateria import ler_kit, raster


def main(dll, saida):
    root = Path(__file__).resolve().parent
    kit = next((root / "entradas").glob("*.zip"))
    b, _, _ = ler_kit(kit)
    doc = fitz.open(stream=b, filetype="pdf")
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        arq = Path(tmp) / "teste.png"
        for dpi in (200, 300, 400, 600):
            for canto in (True, False):
                if canto:
                    im = doc[0].get_pixmap(
                        dpi=dpi, colorspace=fitz.csRGB, clip=fitz.Rect(865, 0, 1105, 155) * (72 / 25.4)
                    )
                    im.save(arq)
                else:
                    img = raster(doc, 33.6, 25 / 25.4, 8.4, 120 / 25.4, dpi, 42)
                    Image.fromarray(img).save(arq)
                for orientacao in ["normal", "espelho"]:
                    if orientacao == "espelho":
                        with Image.open(arq) as src:
                            pic = src.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                        pic.save(arq)
                    r = subprocess.run(
                        [
                            sys.executable,
                            "-B",
                            str(root / "prova.py"),
                            str(dll),
                            str(arq),
                            "--ppi",
                            str(dpi),
                        ]
                        + (["--canto"] if canto else []),
                        stdout=subprocess.PIPE,
                        check=False,
                    )
                    res = json.loads(r.stdout)
                    out.append(
                        dict(
                            ppi=dpi,
                            canto=canto,
                            orientacao=orientacao,
                            reconhecido=res["marcador_R04_exato"],
                            erros=res["modulos_divergentes"],
                            codigo=res["resultado"]["retorno"] & 65535,
                        )
                    )
                    assert res["marcador_R04_exato"] == (orientacao == "normal")
    saida.mkdir(exist_ok=True, parents=True)
    (saida / "autoteste.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("worker", type=Path)
    p.add_argument("saida", type=Path)
    a = p.parse_args()
    main(a.worker, a.saida)
