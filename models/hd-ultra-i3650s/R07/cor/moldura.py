"""Isola a localização da moldura pelo mesmo detector nativo de cor."""

from ensaios import modelo, recorte, vetor, R05, fitz, ler_kit, UC_HOOK_CODE, ERROS_MOLDURA, entradas
from cor import AX, CX
from carta import Carta
import csv, argparse, gc
from pathlib import Path

COMP = {0x10129E6C: "esquerda", 0x1012A14B: "direita", 0x1012A3BD: "superior", 0x1012A527: "inferior"}


def medir(dll, im, ppi, caso):
    c = Carta(dll)
    r = {
        "ppi": ppi,
        "caso": caso,
        "minimo_vertical_px": 3 * ppi,
        "minimo_horizontal_px": 5 * ppi,
        "esquerda": None,
        "direita": None,
        "superior": None,
        "inferior": None,
        "primeiro_minimo": None,
        "retorno": None,
        "erro": None,
        "endereco": None,
    }

    def tap(u, a, sz, ctx):
        if a in COMP:
            assert u.reg_read(AX) == (3 if COMP[a] in ["esquerda", "direita"] else 5) * ppi
            x = u.reg_read(CX)
            r[COMP[a]] = x if x < 2**31 else x - 2**32
        elif a in ERROS_MOLDURA:
            r["erro"] = ERROS_MOLDURA[a]
            r["endereco"] = hex(a)
        elif a == 0x1012BC46 and r["esquerda"] is None:
            anterior = r["primeiro_minimo"]
            x = int(u.reg_read(AX)) & 255
            r["primeiro_minimo"] = min(x, anterior if anterior is not None else 255)

    for a in [*COMP, *ERROS_MOLDURA, 0x1012BC46]:
        c.u.hook_add(UC_HOOK_CODE, tap, begin=a, end=a)
    dado = c.carta(im, ppi, metodo=0x101296B0)
    r["retorno"] = dado["retorno"]
    if r["retorno"] == 1:
        assert not r["erro"] and all(r[k] is not None for k in COMP.values())
    else:
        assert r["erro"]
    del c
    gc.collect()
    return r


def main(dll, saida):
    entradas(dll)
    livro = fitz.open(
        stream=ler_kit(R05 / "entradas" / "CAMP_HD_Ultra_Full_Calibration_R04B.zip")[0], filetype="pdf"
    )
    linhas = []
    for ppi in [200, 600, 1200]:
        base = recorte(livro, ppi)
        casos = [("base", {})] + [(f"preto_{n}", {"preto": n}) for n in [1, 2, 3, 4, 5, 10]]
        if ppi <= 600:
            casos.extend([(f"fase_px_0_{v}", {"fase_px": [0, v]}) for v in (0.25, 0.50, 0.75)])
            casos.extend(
                [(f"sigma_mm_{v}", {"sigma_mm": v}) for v in (0.04, 0.06, 0.08, 0.10, 0.15, 0.20)]
            )
        else:
            casos = [(n, p) for n, p in casos if n in ["base", "preto_3", "preto_5", "preto_10"]]
        for nome, p in casos:
            im = modelo(vetor(livro, base, ppi, p), ppi, p)
            r = medir(dll, im, ppi, nome)
            print(r, flush=True)
            linhas.append(r)
            del im
        del base
        gc.collect()
    with saida.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dll", type=Path)
    p.add_argument("saida", type=Path)
    a = p.parse_args()
    main(a.dll, a.saida)
