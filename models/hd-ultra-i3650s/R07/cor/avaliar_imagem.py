"""Reproduz a etapa de cor para um recorte RGB de 8 × 7 polegadas. Não abre o scanner."""

from pathlib import Path
import argparse, json, hashlib, csv
from PIL import Image
import numpy as np
from ensaios import entradas, executar, linear
from cor import DLL, IT8


def ler(path, ppi, codificacao):
    with Image.open(path, formats=["PNG", "TIFF"]) as im:
        if im.mode != "RGB" or getattr(im, "n_frames", 1) != 1:
            raise ValueError("Forneça uma única imagem RGB de três canais e 8 bits por canal.")
        w, h = im.size
        if abs(w - 8 * ppi) > 1 or abs(h - 7 * ppi) > 1:
            raise ValueError(
                f"O recorte a {ppi} ppi deve ter aproximadamente {8*ppi} × {7*ppi} pixels (±1 px)."
            )
        if im.format == "TIFF" and im.tag_v2.get(258) != (8, 8, 8):
            raise ValueError("TIFF precisa ser RGB 8 bits por canal.")
        if im.format == "PNG":
            with path.open("rb") as f:
                if f.read(25)[24] != 8:
                    raise ValueError("PNG precisa ser RGB 8 bits por canal.")
        meta = dict(
            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            largura=w,
            altura=h,
            codificacao_declarada=codificacao,
            tem_perfil_icc=bool(im.info.get("icc_profile")),
        )
        pixels = np.array(im, dtype=np.uint8)
    if codificacao == "srgb":
        pixels = linear(pixels)
    return pixels, meta


def main(a):
    img, tab, _ = entradas(a.dll)
    primeira, m1 = ler(a.imagem, a.ppi, a.codificacao)
    segunda, m2 = (None, None) if a.segunda is None else ler(a.segunda, a.ppi, a.codificacao)
    if m2 is not None and m2["sha256"] == m1["sha256"]:
        print("Atenção. Os dois arquivos são idênticos. Não há evidência de nova captura.")
    if m1["tem_perfil_icc"] or (m2 and m2["tem_perfil_icc"]):
        print("Há perfil ICC incorporado. Somente a codificação declarada será aplicada.")
    r, linhas = executar(img, tab, primeira, a.ppi, "imagem_externa", {}, segunda, True)
    r.update(
        dll=DLL,
        it8=IT8,
        entrada_1=m1,
        entrada_2=m2,
        aviso="Simulação do motor sobre arquivo externo de origem não verificada. A consulta de matriz é simulada.",
    )
    a.saida.mkdir(exist_ok=False, parents=True)
    (a.saida / "externa.json").write_text(
        json.dumps(r, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    if linhas:
        with (a.saida / "externa_campos.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["campo", "usado", "dE76", "dE00"])
            w.writerows(linhas)
    print(r["resultado"], r["etapa"], r["codigo"], r.get("segunda", "sem segunda passagem"))
    if r["verificacao"]:
        print(
            "Média nativa",
            r["verificacao"]["ale"],
            "Média independente dE00",
            r["verificacao"].get("media00_288"),
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dll", type=Path)
    p.add_argument("imagem", type=Path, help="Primeira imagem, RGB linear ou prévia sRGB.")
    p.add_argument("saida", type=Path, help="Pasta nova para os resultados externos.")
    p.add_argument("--codificacao", choices=["linear", "srgb"], required=True)
    p.add_argument("--ppi", type=int, choices=[200, 300, 400, 600, 1200], required=True)
    p.add_argument(
        "--segunda", type=Path, help="Imagem já corrigida. Se ausente, aplica a matriz à primeira imagem."
    )
    main(p.parse_args())
