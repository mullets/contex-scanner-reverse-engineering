"""Controle vetorial temporário em RAM. Conserva a abertura interna da moldura."""

import argparse, csv, hashlib, gc
from pathlib import Path
from ensaios import modelo, recorte, vetor, R05, fitz, ler_kit, executar, entradas
from moldura import medir


def quadro(espessura):
    doc = fitz.open(
        stream=ler_kit(R05 / "entradas" / "CAMP_HD_Ultra_Full_Calibration_R04B.zip")[0], filetype="pdf"
    )
    p = doc[0]
    original = b"n 45 425 156.5 105 re f*"
    delta = espessura - 0.5
    novo = f"n {45-delta:g} {425-delta:g} {156.5+2*delta:g} {105+2*delta:g} re f*".encode()
    assert len(p.get_contents()) == 1
    idx = p.get_contents()[0]
    b = doc.xref_stream(idx)
    assert b.count(original) == 1 and b"n 45.5 425.5 155.5 104 re f*" in b
    if delta:
        doc.update_stream(idx, b.replace(original, novo))
    return doc


CASOS = {
    "base": {},
    "vertical_0.5px": dict(fase_px=[0, 0.5]),
    "angulo_0.25": dict(angulo=0.25),
    "preto_5": dict(preto=5),
    "preto_10": dict(preto=10),
    "sigma_mm_0.10": dict(sigma_mm=0.10),
    "sigma_mm_0.15": dict(sigma_mm=0.15),
    "escala_0.98": dict(escala=0.98),
    "expoente_0.9": dict(expoente=0.9),
}


def main(dll, destino, modo):
    img, tab, _ = entradas(dll)
    with destino.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "ppi",
                "espessura_mm",
                "caso",
                "modo",
                "detector",
                "motivo",
                "etapa",
                "eax",
                "ale",
                "media00",
                "pior00",
                "sha256_pixels",
            ]
        )
        for ppi in [200, 300, 400, 600, 1200]:
            for mm in ([0.75] if modo == "cadeia" else [0.5, 0.75, 1.0] if ppi == 200 else [0.5, 0.75]):
                livro = quadro(mm)
                base = recorte(livro, ppi)
                for nome, p in CASOS.items():
                    if modo == "cadeia" and nome != "base":
                        continue
                    im = modelo(vetor(livro, base, ppi, p), ppi, p)
                    if modo == "cadeia":
                        r, _ = executar(img, tab, im, ppi, nome, p)
                        v = r["verificacao"] or {}
                        t = [
                            r["calibracao"]["carta"],
                            r["calibracao"]["moldura"],
                            r["etapa"],
                            r["codigo"],
                            v.get("ale"),
                            v.get("media00_288"),
                            v.get("max00"),
                        ]
                    else:
                        r = medir(dll, im, ppi, nome)
                        t = [r["retorno"], r["erro"], None, None, None, None, None]
                    print(ppi, mm, nome, *t, flush=True)
                    w.writerow([ppi, mm, nome, modo, *t, hashlib.sha256(im).hexdigest()])
                    f.flush()
                    del im
                livro.close()
                del base
                gc.collect()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dll", type=Path)
    p.add_argument("saida", type=Path)
    p.add_argument("--modo", choices=["detector", "cadeia"], default="detector")
    a = p.parse_args()
    main(a.dll, a.saida, a.modo)
