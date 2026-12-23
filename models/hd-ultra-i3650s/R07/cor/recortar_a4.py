"""Extrai a janela IT8 de uma captura A4 R07 em pé e alinhada a 600 ppi, sem redimensionamento."""

import argparse, json, hashlib
from pathlib import Path
from PIL import Image
import numpy as np


def recortar(arquivo, saida):
    with Image.open(arquivo, formats=["TIFF", "PNG"]) as img:
        if img.mode != "RGB" or getattr(img, "n_frames", 1) != 1:
            raise ValueError("Forneça um PNG ou TIFF RGB de uma página.")
        if img.format == "TIFF" and img.tag_v2.get(258) != (8, 8, 8):
            raise ValueError("Use uma cópia RGB de 8 bits por canal para análise. Preserve o original.")
        if img.format == "PNG" and arquivo.open("rb").read(25)[24] != 8:
            raise ValueError("O PNG precisa ter 8 bits por canal.")
        w, h = img.size
        if abs(w - 4961) > 2 or abs(h - 7016) > 2:
            raise ValueError(
                f"Imagem de {w} × {h} px. Use a página inteira a 600 ppi, com aproximadamente 4961 × 7016 px. Não redimensione."
            )
        x, y = round(3.4 * 600 / 25.4), round(18.2 * 600 / 25.4)
        roi = img.crop((x, y, x + 4800, y + 4200))
        saida.mkdir(exist_ok=True, parents=True)
        out = saida / "janela.png"
        if out.exists():
            raise FileExistsError(out)
        roi.save(out, dpi=(600, 600))
        with Image.open(out) as ver:
            assert np.array_equal(np.asarray(roi), np.asarray(ver))
        meta = dict(
            origem_sha256=hashlib.sha256(arquivo.read_bytes()).hexdigest(),
            saida_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
            dimensoes=[w, h],
            recorte_xywh_px=[x, y, 4800, 4200],
            icc=bool(img.info.get("icc_profile")),
            observacao="Usa a borda física da página A4 como origem. Não estima rotação, escala ou perfil de cor.",
        )
        (saida / "recorte.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
        return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("entrada", type=Path)
    p.add_argument("saida", type=Path)
    a = p.parse_args()
    print(recortar(a.entrada, a.saida))
