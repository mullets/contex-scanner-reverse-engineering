"""Reexecuta os ensaios da R07 com o PDF integral fornecido na chamada."""

import argparse
import hashlib
import json
import gc
import subprocess
import sys
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("r07", type=Path, help="Diretório da R07 com basico e r06")
p.add_argument("dll", type=Path)
p.add_argument("pdf", type=Path, help="Folha completa R08")
p.add_argument("saida", type=Path)
p.add_argument(
    "--con", nargs=2, type=Path, help="Opcional. Dois diagnósticos históricos na ordem do ensaio da R06."
)
p.add_argument("--parte", choices=["capturas", "ciclos", "alinhamento", "basico6", "todos"], default="todos")
args = p.parse_args()
r07 = args.r07.resolve()
r06 = r07 / "r06"
pdf = args.pdf.resolve()
dll = args.dll.resolve()
saida = args.saida.resolve()


def ler_arquivo(caminho):
    assert Path(caminho).resolve() == pdf
    return pdf.read_bytes(), None, None


def salvar(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def capturas(out):
    sys.path.insert(0, str(r07 / "basico"))
    import captura

    for nome, ppi in [("base", 1200)] + [(n, 600) for n in captura.CASOS]:
        with captura.fitz.open(pdf) as folha:
            m = captura.Captura(dll, folha[0], ppi, nome)
            resultado = m.executar()
            destino = out / f"{nome}-{ppi}.json"
            salvar(destino, resultado)
            if nome in ("base", "sem_preto") and resultado["retorno"] == "0x0" and not resultado["parada"]:
                m.salvar_somas(destino.with_suffix(".npz"))
            print(destino.name, resultado["retorno"], resultado["parada"], flush=True)
            del m
        gc.collect()


def alinhamento(out):
    sys.path.insert(0, str(r06 / "alinhamento"))
    import osa, bancada

    osa.ler_kit = bancada.ler_kit = ler_arquivo
    bancada.lib = dll
    bancada.kit = pdf
    bancada.out = out
    r = {}
    for nome, ini, sigma, ac in [
        ("desfoque", 0.0, 1.0, False),
        ("assimetrico", [0.0, 1.0, -1.5, 2.0, 0.0], 0.5, True),
        ("nominal", 0.0, 0.5, False),
    ]:
        r[nome] = bancada.caso(nome, ini, sigma, ac)
        salvar(out / "ciclos.json", r)
        gc.collect()
    salvar(out / "controles.json", bancada.controles())


def executar(nome, func):
    if args.parte not in (nome, "todos"):
        return
    out = saida / nome
    out.mkdir(parents=True, exist_ok=True)
    print(nome, hashlib.sha256(pdf.read_bytes()).hexdigest(), flush=True)
    func(out)


executar("capturas", capturas)
executar("alinhamento", alinhamento)


def basico6(out):
    import contextlib

    sys.path.insert(0, str(r06 / "basico"))
    import basico, preto

    argv = sys.argv
    try:
        for modulo, nome in [(basico, "resultados.json"), (preto, "preto.json")]:
            modulo.ler_kit = ler_arquivo
            sys.argv = [modulo.__file__, str(dll), str(pdf)]
            if args.con and modulo is basico:
                sys.argv += ["--con", *[str(x) for x in args.con]]
            with (out / nome).open("w", encoding="utf-8") as arquivo:
                with contextlib.redirect_stdout(arquivo):
                    modulo.main()
    finally:
        sys.argv = argv


def ciclos(out):
    def testar(nome, *opcoes):
        subprocess.run(
            [
                sys.executable,
                "-B",
                str(r07 / "basico" / "ciclo.py"),
                str(dll),
                str(out / f"{nome}.json"),
                "--pdf",
                str(pdf),
                *opcoes,
            ],
            check=True,
        )

    testar("base-1200", "--ppi", "1200")
    testar("base-600")
    for nome in [
        "linear",
        "linear_zero",
        "linear_sem_preto",
        "sem_preto",
        "falha_rgb",
        "erro_leitura",
        "erro_preto",
    ]:
        testar(nome, "--modo", nome)
    testar("falha_perfil", "--falha", "7")


executar("basico6", basico6)
executar("ciclos", ciclos)
