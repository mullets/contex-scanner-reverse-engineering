"""Executa no PDF completo da R08 os ensaios aplicáveis do acervo R04 e R04B."""

from pathlib import Path
import argparse, json, hashlib, shutil, subprocess, sys, tempfile, zipfile, os
from concurrent.futures import ThreadPoolExecutor

HERE = Path(__file__).resolve().parent
DIGEST = "2af4aca94c16b14668b2563de621c2ff0f09f37929595e337fe05879216cf966"


def preparar(base, pdf, temp):
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Este ensaio foi preparado para o PDF R08 com seta.")
    if base.is_file():
        if (
            hashlib.sha256(base.read_bytes()).hexdigest()
            != "b3c16bcfc4e39114b309b9df170595ed554480c47a2c91630238afac7c74e9f5"
        ):
            raise ValueError("Confira a versão do pacote R04B")
        with zipfile.ZipFile(base) as z:
            z.extractall(temp)
        src = temp / "HD_Ultra_R04"
    else:
        src = temp / "HD_Ultra_R04"
        shutil.copytree(base, src)
    assert (src / "estresse/leitor/defeitos.py").is_file()
    for f in src.glob("*Full_Calibration*.pdf"):
        f.unlink()
    shutil.copy(pdf, src)

    def editar(nome, par):
        arq = src / nome
        s = arq.read_text()
        for a, b in par:
            assert a in s, (nome, a)
            s = s.replace(a, b)
        arq.write_text(s)

    def trecho(nome, start, end):
        txt = (src / nome).read_text()
        return txt[txt.index(start) : txt.index(end, txt.index(start))]

    for f in ["estresse/leitor/defeitos.py", "estresse/cor/controles.py", "validacao/ensaiar_localizador.py"]:
        editar(f, [("Full_Calibration_R04.pdf", "Full_Calibration_R08.pdf")])
    editar(
        "estresse/trama/estresse_trama.py",
        [("37eafa3967f1198c122f700db954971c2f975f34601bbe4a6726921a5d7f1b70", DIGEST)],
    )
    # R08 foi entregue somente como PDF. Não usar o SVG antigo em seu lugar.
    editar(
        "testes/verificar.py",
        [
            ("ROOT/(NAME+'.pdf')", "next(ROOT.glob('*Full_Calibration_R08.pdf'))"),
            (trecho("testes/verificar.py", "    svg=ET.parse", "    ref=matriz_referencia"), ""),
        ],
    )
    editar(
        "testes/motores.py",
        [
            (
                "('Inkscape-SVG',['inkscape',str(file.with_suffix('.svg'))",
                "('Inkscape-PDF',['inkscape','--pdf-poppler',str(file)",
            )
        ],
    )
    for nm, st, en in [
        ("trama", "        svg=file.with_suffix", "        for dpi"),
        ("setores", "            t=file.with_suffix", "            for engine"),
    ]:
        k = "testes/" + nm + ".py"
        editar(k, [(trecho(k, st, en), "")])
    # Conferência independente do desenho vetorial da seta na página renderizada.
    avaliar = """                xx=np.arange(int(535*scale),int(570*scale))
                yy=np.arange(int(0*scale),int(26*scale))
                X=np.abs((xx+.5)/scale-552.5)[None,:]
                Y=((yy+.5)/scale)[:,None]
                previsto=((Y>=3)&(Y<14)&(X<=Y-3))|((Y>=14)&(Y<22)&(X<=3.75))
                real=pix[yy[:,None],xx[None,:]].mean(axis=-1)<128
                intersecao=int(np.count_nonzero(previsto&real))
                uniao=int(np.count_nonzero(previsto|real))
                stats.update(seta_intersecao_px=intersecao,seta_uniao_px=uniao,seta_iou=round(intersecao/uniao,7),
                    seta_area_mm2=round(float(np.count_nonzero(real))/scale**2,5))
"""
    editar(
        "testes/motores.py",
        [
            (
                "                out['motores'].append(stats)",
                avaliar + "                out['motores'].append(stats)",
            )
        ],
    )
    editar("fonte/prova_a4.py", [("R04", "R08")])
    editar("fonte/plotter.py", [("R04", "R08")])
    return src


def rodar(d, saida, arq, ref=None, grupo="tudo", fotos=None, tiff=None, vetores=None):
    p = d / arq
    it = d / "R220702.it8"
    resumo = {}

    def run(rel, st, *args, stdout=None):
        out = saida / st
        out.mkdir(exist_ok=True, parents=True)
        sc = d / (st + "/" + rel + ".py")
        params = [out if a == "OUT" else out / a[4:] if str(a).startswith("OUT:") else a for a in args]
        cmd = [sys.executable, "-B", str(sc), *map(str, params)]
        print(">>>", st, rel, flush=True)
        proc = subprocess.run(
            cmd,
            cwd=d,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env={**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"},
        )
        resumo[st + "/" + rel] = proc.returncode
        if proc.returncode:
            print("ERRO", rel, proc.stderr.decode()[-900:], flush=True)
        elif stdout:
            (out / stdout).write_bytes(proc.stdout)
        return proc.returncode

    def extra():
        run("trama", "testes", "--saida", "OUT")
        run("setores", "testes", "--saida", "OUT")
        run("motores", "testes", it, "--saida", "OUT")

    def web():
        run("defeitos", "estresse/leitor", d, "--saida", "OUT", *(["--referencia", ref] if ref else []))
        run("regressao", "estresse/leitor", "--saida", "OUT")
        run("teste_html", "estresse/geometria", "--saida", "OUT")

    def marcador():
        opcao = ["--tiff", tiff] if tiff else []
        run("marcador", "testes", "--saida", "OUT", "--pdf", p, *opcao)
        run("ensaiar_localizador", "validacao", "--saida", "OUT", "--pdf", p, *opcao)

    def primario():
        run(
            "estresse_trama",
            "estresse/trama",
            p,
            "--saida",
            "OUT",
            "--convergencia",
            *(["--referencia", ref] if ref else [])
        )
        marcador()
        run("verificar", "testes", it, stdout="resultado.txt")
        run("controles", "testes", it, "--saida", "OUT")
        run("negativos_carta", "testes", it, p, "--saida", "OUT:negativos_carta.json")
        run("trama", "testes", "--saida", "OUT")
        run("setores", "testes", "--saida", "OUT")
        run(
            "cor00",
            "validacao",
            it,
            p,
            "--json",
            "OUT:cor00.json",
            *(["--vetores", vetores] if vetores else [])
        )
        run("teste_cor00", "validacao", it, p, "--json", "OUT:teste_cor00.json", "--lcms")
        run("cabecalho", "validacao", "--saida", "OUT")
        run(
            "emendas",
            "validacao",
            "--saida",
            "OUT",
            "--pdf",
            p,
            *(["--tiff", ref] if ref and ref.suffix == ".bin" else [])
        )
        if ref:
            run("geometria", "testes", ref, "--pdf", p, "--saida", "OUT")
            if ref.suffix == ".bin":
                run("zigue", "validacao", ref, "--pdf", p, "--saida", "OUT")
                run("sensibilidade_zigue", "validacao", ref, "--pdf", p, "--saida", "OUT")
        run(
            "abertura",
            "estresse/cor",
            "--pdf",
            p,
            "--posicoes",
            d / "dados/posicoes.csv",
            "--it8",
            it,
            "--cor00",
            d / "validacao/cor00.py",
            "--saida",
            "OUT",
        )
        run("controles", "estresse/cor", "--r04", d, "--it8", it, stdout="controles.txt")

    def grande():
        run("motores", "testes", it, "--saida", "OUT")
        run("janela", "validacao", "--pdf", p, "--saida", "OUT", "--teste-tiff")

    def complementos():
        (saida / "testes").mkdir(exist_ok=True, parents=True)
        if run("prova_a4", "fonte") == 0:
            shutil.copyfile(d / "testes/prova_a4.json", saida / "testes/prova_a4_temporaria.json")
        if fotos:
            g, h = [f.resolve() for f in fotos]
            run("foto", "validacao", g, h, "--saida", "OUT")
            run("medir", "fonte", g, h, "OUT:metrologia")

    def bobina():
        if run("plotter", "fonte") != 0:
            return
        out = saida / "estresse/geometria"
        out.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(d / "inspecao/plotter.json", out / "bobina_temporaria.json")
        run(
            "ensaios",
            "estresse/geometria",
            d / "inspecao/CAMP_HD_Ultra_Plotter_24_R08.pdf",
            "--saida",
            "OUT:simulacoes",
        )

    if grupo == "tudo":
        with ThreadPoolExecutor(2) as pool:
            list(pool.map(lambda f: f(), [web, primario]))
        grande()
        bobina()
        complementos()
    else:
        {
            "original": marcador,
            "extra": extra,
            "web": web,
            "primario": primario,
            "grande": grande,
            "bobina": bobina,
            "complementos": complementos,
        }[grupo]()
    (saida / ("estado_" + grupo + ".json")).write_text(
        json.dumps(
            dict(pdf=arq, sha256=DIGEST, comparacao_externa=bool(ref), saidas=sorted(resumo.items())),
            ensure_ascii=False,
            indent=2,
        )
        + "\n"
    )
    if any(resumo.values()):
        raise SystemExit("Falha em um ou mais ensaios.")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument(
        "--base", type=Path, default=HERE / "../../../pacotes/CAMP_HD_Ultra_Full_Calibration_R04B.zip"
    )
    a.add_argument("--pdf", type=Path, default=HERE / "../../CAMP_HD_Ultra_Full_Calibration_R08.pdf")
    a.add_argument("--saida", type=Path, required=True)
    a.add_argument("--referencia", type=Path)
    a.add_argument("--tiff", type=Path)
    a.add_argument("--vetores", type=Path)
    a.add_argument("--fotos", type=Path, nargs=2, metavar=("GERAL", "DETALHE"))
    a.add_argument("--grupo", default="tudo")
    arg = a.parse_args()
    if arg.tiff:
        with arg.tiff.open("rb") as f:
            if (
                hashlib.file_digest(f, "sha256").hexdigest()
                != "cb641f65d2ecefc9c8deaf18e6b6e47cb73b5e2fe54b5fdb57c7964311eb131d"
            ):
                a.error("Use o TIFF privado da digitalização original.")
    if arg.referencia and arg.referencia.suffix != ".bin":
        a.error("Forneça o mapa de intensidades .bin da digitalização de referência.")
    if arg.saida.exists() and arg.grupo == "tudo":
        a.error("Use uma pasta de saída nova.")
    with tempfile.TemporaryDirectory() as tmp:
        root = preparar(arg.base.resolve(), arg.pdf.resolve(), Path(tmp))
        rodar(
            root,
            arg.saida.resolve(),
            arg.pdf.name,
            arg.referencia.resolve() if arg.referencia else None,
            arg.grupo,
            arg.fotos,
            arg.tiff.resolve() if arg.tiff else None,
            arg.vetores.resolve() if arg.vetores else None,
        )
