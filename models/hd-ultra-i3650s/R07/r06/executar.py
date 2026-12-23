"""Executa baterias por tarefa com a DLL x86 emulada. Sem conexão com scanner."""

import argparse, sys, subprocess, json, os, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "r05"))
from bateria import Tarefa, ler_kit, raster, fitz, np


def ler(c):
    return json.loads(c.read_text(encoding="utf-8"))


def salvar(c, obj):
    c.write_text(
        json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dll", type=Path)
    p.add_argument("pasta_nova", type=Path)
    opt = p.parse_args()
    if not __debug__:
        raise RuntimeError("Use o Python sem otimização.")
    dll = opt.dll.resolve()
    out = opt.pasta_nova.resolve()
    kit = ROOT / "r05" / "entradas" / "CAMP_HD_Ultra_Full_Calibration_R04B.zip"
    perfil = ler(ROOT / "r05" / "perfil" / "resultado_perfil.json")
    nomes = perfil["configuracoes"]["ToW42/FullCalib.ini"]["tarefas_ativas"]
    out.mkdir(parents=True, exist_ok=False)

    def rodar(script, *args, stdout=None):
        subprocess.run(
            [sys.executable, "-B", str(ROOT / script), str(dll), *map(str, args)],
            stdout=stdout,
            check=True,
            env={**os.environ, "CAMP_R05": str(ROOT / "r05")},
        )

    dados = dict(
        arquivo=kit.name,
        sha256_kit=hashlib.sha256(kit.read_bytes()).hexdigest(),
        perfil="ToW42/FullCalib.ini",
        metodo="Baterias independentes ordenadas. Sem conexão física. A etapa 2 é parcial.",
        tarefas=[],
    )

    def etapa(i, **valores):
        print(i, nomes[i - 1], valores, flush=True)
        dados["tarefas"].append(dict(tarefa=nomes[i - 1], **valores))
        salvar(out / "resumo.json", dados)

    b, _, ref = ler_kit(kit)
    l = Tarefa(dll)
    with fitz.open(stream=b, filetype="pdf") as doc:
        v = l.processar(lambda x, y, w, h, dpi: raster(doc, x, y, w, h, dpi, 42))
    v["diferencas"] = int(np.count_nonzero((l.amostras < v["limiar"]) != ref))
    salvar(out / "marcador.json", v)
    assert v["diferencas"] == v["retorno"] == 0 and v["IT8"] == "R220702.it8" and v["parser"] == 1
    etapa(1, retorno=v["retorno"], modulos=int(ref.size), erros=v["diferencas"], tabela=v["IT8"])
    with (out / "basico.json").open("w", encoding="utf-8") as f:
        rodar("basico/basico.py", kit, stdout=f)
    vb = ler(out / "basico.json")
    orig = ler(ROOT / "basico" / "resultados.json")
    assert all(vb[k] == orig[k] for k in ("janelas", "cores_pdf_aproximadas", "controles"))
    with (out / "preto.json").open("w", encoding="utf-8") as f:
        rodar("basico/preto.py", kit, stdout=f)
    preto = ler(out / "preto.json")
    assert preto == ler(ROOT / "basico" / "preto.json")
    assert all(v["preto_PDF"]["LineIsBlack"] for v in preto.values())
    etapa(
        2,
        preto_600=preto["600"]["preto_PDF"],
        estado="Parcial, sem retorno global. Geometria e controles de sinal.",
        controles=len(vb["controles"]),
    )
    rodar("alinhamento/bancada.py", out / "alinhamento")
    a = ler(out / "alinhamento" / "ciclos.json")
    assert a["desfoque"]["retorno"] == "0x80370401"
    for k in ["assimetrico", "nominal"]:
        assert (
            a[k]["retorno"] == "0x0"
            and a[k]["ultima"]["flags"] == [1] * 4
            and a[k]["ultima"]["estados"] == [10] * 5
        )
    q = a["assimetrico"]
    etapa(
        3,
        retorno=q["retorno"],
        leituras=q["leituras"],
        amplitude_inicial_px=q["primeira"]["amplitude_y"],
        amplitude_final_px=q["ultima"]["amplitude_y"],
        x=q["ultima"]["x"],
    )
    rodar("perfil/empty.py", "--saida", out / "perfil")
    e = ler(out / "perfil" / "empty.json")["fim_600"]
    assert e["retorno"] == "0x0"
    etapa(4, retorno=e["retorno"], linhas_simuladas=e["linhas"])
    rodar("perfil/matriz.py", "--saida", out / "perfil")
    (out / "cor").mkdir()
    ma = out / "perfil" / "matrizes.json"
    rodar("cor/calibrar.py", out / "cor" / "encadeado.json", "--matrizes", ma)
    pares = ler(out / "cor" / "encadeado.json")["passagens"]
    for par in pares:
        assert par["calibracao"]["retorno_eax"] == par["verificacao"]["retorno_eax"] == "0x0"
    base = next(v for v in pares if v["ppi"] == 600)
    etapa(
        5,
        retorno=base["calibracao"]["retorno_eax"],
        ppi=600,
        campos=288,
        erro_interno=base["calibracao"]["media_de00"],
    )
    rodar("cor/conferir_de00.py", "--campos", out / "perfil" / "campos_600.csv")
    rodar("cor/cor.py", out / "cor", "--matrizes", ma)
    d = ler(out / "cor" / "decisoes.json")
    aprovadas = [
        v
        for v in d["ensaios_raster"]
        if v["caso"] == "segunda_passagem_modelada" and v["retorno_eax"] == "0x0"
    ]
    assert len(aprovadas) == 5
    v = base["verificacao"]
    etapa(
        6,
        retorno=v["retorno_eax"],
        ppi=[j["ppi"] for j in aprovadas],
        media_de76=v["ale"],
        campos_na_media=v["usados"],
        limite=d["limite"],
    )


if __name__ == "__main__":
    main()
