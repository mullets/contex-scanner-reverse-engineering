"""Compara os resultados da folha R08 às saídas preservadas da R07 e da R06."""

from pathlib import Path
import argparse
import csv
import hashlib
import json
import numpy as np

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("r07", type=Path)
p.add_argument("pdf", type=Path)
p.add_argument("resultados", type=Path)
p.add_argument("--gravar", action="store_true", help="Criar resumo.json e casos.csv na pasta dos resultados.")
args = p.parse_args()
orig = args.r07
d = args.resultados


def ler(path):
    return json.loads(path.read_text(encoding="utf-8"))


def exigir(ok, motivo):
    if not ok:
        raise ValueError(motivo)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checar_capturas():
    files = sorted((orig / "basico/resultados").glob("*.json"))
    exigir(len(files) == 11, "Esperava 11 capturas de referência")
    for old in files:
        dados = ler(d / "capturas" / old.name)
        exigir(dados == ler(old), old.name)
        c = dados["parada"] or dados["retorno"]
        linhas.append(["captura", old.stem, dados["ppi"], c, "", "igual"])
        if old.stem.startswith(("base-", "sem_preto-")):
            cache = old.with_suffix(".npz").name
            with np.load(d / "capturas" / cache, allow_pickle=False) as a, np.load(
                orig / "basico" / cache, allow_pickle=False
            ) as b:
                exigir(set(a.files) == set(b.files), cache)
                for k in a.files:
                    exigir(np.array_equal(a[k], b[k]), (cache, k))
    resumo["capturas"] = len(files)
    resumo["arquivos_npz_conferidos"] = 3


def checar_ciclos():
    files = sorted((orig / "basico/ciclos").glob("*.json"))
    exigir(len(files) == 10, "Esperava 10 ciclos de referência")
    for old in files:
        alvo = ler(old)
        novo = ler(d / "ciclos" / old.name)
        exigir(novo["sha_pdf"] == resumo["pdf_sha256"], old.name)
        exigir(novo["pdf"] == args.pdf.name, old.name)
        for k in ("sha_pdf", "pdf"):
            alvo.pop(k)
            novo.pop(k)
        exigir(novo == alvo, old.name)
        linhas.append(["ciclo", old.stem, novo["ppi"], novo["retorno"], len(novo["transferencias"]), "igual"])
    resumo["ciclos"] = len(files)


def checar_basico6():
    for name in ["preto.json", "resultados.json"]:
        antes = ler(orig / "r06/basico" / name)
        novo = ler(d / "basico6" / name)
        if name == "resultados.json":
            if not novo["perfis"]:
                antes["perfis"] = []
            resumo["perfis_historicos_opcionais"] = len(novo["perfis"])
            resumo["controles_sinal"] = len(novo["controles"])
        else:
            resumo["transicao_preto_mm"] = {
                dpi: info["fluxo_hipotetico"]["mudancas"][-1]["y_mm"] for dpi, info in novo.items()
            }
        exigir(antes == novo, name)


def checar_alinhamento():
    for name in ["controles.json", "ciclos.json"]:
        exigir(ler(orig / "r06/alinhamento" / name) == ler(d / "alinhamento" / name), name)
    ciclos = ler(d / "alinhamento/ciclos.json")
    r07 = ler(orig / "checagens/alinhar.json")
    r07.pop("sha256_pdf")
    exigir(r07 == ciclos["assimetrico"], "Diferença de alinhamento com R07")
    for nome, v in ciclos.items():
        csvnome = nome + ".csv"
        exigir(
            (d / "alinhamento" / csvnome).read_text() == (orig / "r06/alinhamento" / csvnome).read_text(),
            csvnome,
        )
        linhas.append(["alinhamento", nome, 600, v["retorno"], "", "igual"])
    x = ler(d / "alinhamento/controles.json")
    resumo["alinhamento"] = {
        nome: {k: info[k] for k in ["retorno", "leituras", "emendas_validas_em_todas"]}
        for nome, info in ciclos.items()
    }
    resumo["controles_emenda"] = {
        "deslocamentos": len(x["deslocamentos"]),
        "posicoes_e_desfoques": sum(len(g) for g in x["grade"].values()),
        "verificacao_final": len(x["verificacao_final"]),
    }
    resumo["amplitude_y_px"] = [ciclos["assimetrico"][k]["amplitude_y"] for k in ("primeira", "ultima")]


linhas = []
resumo = dict(
    pdf=args.pdf.name,
    pdf_sha256=sha(args.pdf),
    observacao="Simulação em RAM. As rejeições e interrupções dos controles foram preservadas.",
)
checar_basico6()
checar_alinhamento()
checar_ciclos()
checar_capturas()
resumo["diferencas_funcionais"] = 0
dados = json.dumps(resumo, indent=2, ensure_ascii=False)
if args.gravar:
    (d / "resumo.json").write_text(dados + "\n", encoding="utf-8")
    with (d / "casos.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            ["grupo", "cenario", "ppi", "retorno_ou_parada", "envios_de_perfil_tentados", "comparacao"]
        )
        w.writerows(linhas)
print(dados)
