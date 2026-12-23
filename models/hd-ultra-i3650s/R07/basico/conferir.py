"""Verifica os resultados arquivados e opcionalmente repete os testes x86."""

from pathlib import Path
import argparse, json, subprocess, sys
import numpy as np

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--repetir", nargs=2, metavar=("DLL", "KIT"))
args = p.parse_args()
base = Path(__file__).resolve().parent
esperado = {
    "base-600": "0x0",
    "base-1200": "0x0",
    "sem_preto-600": "0x0",
    "somente_rgb-600": "0x0",
    "falha_rgb-600": "0x843703de",
    "falha_cinza-600": None,
    "cinza_transitorio-600": "0x0",
    "sem_branco-600": None,
    "erro_leitura-600": "0x1234",
    "erro_preto-600": "0x1234",
    "fim_com_dados-600": None,
}


def verificar(cond, msg):
    if not cond:
        raise ValueError(msg)


def conferir(nome, retorno):
    d = json.loads((base / "resultados" / (nome + ".json")).read_text(encoding="utf8"))
    verificar(d["retorno"] == retorno, nome)
    verificar((retorno is None) == (d["parada"] is not None), nome)
    if retorno is not None:
        verificar(d["execucoes"]["0x10114df9"] > 0, nome)
    if args.repetir:
        comando = [
            sys.executable,
            "-B",
            str(base / "captura.py"),
            *args.repetir,
            "--caso",
            d["caso"],
            "--ppi",
            str(d["ppi"]),
        ]
        verificar(json.loads(subprocess.check_output(comando)) == d, nome)
    if nome.startswith(("base-", "sem_preto-")):
        with np.load(base / (nome + ".npz"), allow_pickle=False) as z:
            n = 10736 if d["ppi"] == 1200 else 5368
            verificar(np.array_equal(z["cameras"], [n] * 5 + [0] * 3), "comprimentos")
            for campo, cont, cor in [
                ("0x151c", "0x20ec", [240, 241, 237]),
                ("0x1518", "0x20e8", [56, 57, 58]),
                ("0x1524", "0x20f4", [239]),
                ("0x1520", "0x20f0", [57]),
            ]:
                h = d["ppi"] * (2 if campo in ["0x151c", "0x1524"] else 1)
                if nome.startswith("sem_preto-"):
                    cor = [240, 241, 237] if len(cor) == 3 else [239]
                ref = np.full((5, n, len(cor)), cor, dtype=np.int32)
                ref[:, : d["ppi"] // 25] = 2
                verificar(int(z[cont]) == h, cont)
                verificar(np.array_equal(z[campo][: ref.size], (ref * h).ravel()), campo)
            verificar(d["execucoes"].get("0x1010d7ad", 0) == 0, "estado Seek")
    print(nome, retorno if retorno is not None else "repetição limitada")


for nome, ret in esperado.items():
    conferir(nome, ret)
