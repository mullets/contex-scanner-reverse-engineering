"""Ensaios da arte R08 em escala real. O PDF girado é transitório."""

import argparse, tempfile, sys, json, subprocess, shutil, os, hashlib
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("saida", type=Path)
p.add_argument("--modelo", type=Path, default=Path(__file__).resolve().parents[3])
p.add_argument(
    "--grupo", choices=["icc", "rip", "gs", "leitor", "geometria", "faixas", "todos"], default="todos"
)
p.add_argument("--cinza", type=Path)
p.add_argument("--tiff", type=Path)
p.add_argument("--icc", type=Path, nargs=5)
a = p.parse_args()
mod = a.modelo.resolve()
r04 = mod / "R04"
r07 = mod / "R07"
r08 = mod / "R08"
origem = r08 / "CAMP_HD_Ultra_Full_Calibration_R08.pdf"
saida = a.saida.resolve()
saida.mkdir(exist_ok=True, parents=True)
assert (
    hashlib.sha256(origem.read_bytes()).hexdigest()
    == "2af4aca94c16b14668b2563de621c2ff0f09f37929595e337fe05879216cf966"
)
ins = r04 / "inspecao"
it8 = r07 / "r06" / "r05" / "entradas" / "R220702.it8"
sys.path[:0] = [str(ins), str(r04 / "fonte"), str(r04 / "validacao")]


def executar(script, *args):
    subprocess.run([sys.executable, "-B", ins / script, *args], check=True)


def grupo(n):
    return a.grupo in (n, "todos")


if grupo("icc"):
    diretorio = Path("/usr/share/color/icc")
    iccs = a.icc or [
        Path("/usr/share/texlive/texmf-dist/tex/generic/colorprofiles/FOGRA39L_coated.icc"),
        diretorio / "ghostscript" / "default_cmyk.icc",
        diretorio / "sRGB.icc",
        diretorio / "compatibleWithAdobeRGB1998.icc",
        diretorio / "ghostscript" / "rommrgb.icc",
    ]
    executar("prova_icc.py", it8, origem, *iccs, "--destino", saida)
    for i, perfil in enumerate(iccs[:2], 1):
        executar("cadeia_icc.py", it8, origem, perfil, *iccs[2:], "--csv", saida / f"cadeia_P0{i}.csv")
if grupo("rip"):
    import plotter

    with tempfile.TemporaryDirectory() as tmp:
        giro = Path(tmp) / "R08_transitorio_giro_90.pdf"
        plotter.produzir(origem, giro)
        r = plotter.testar(origem, giro)
        (saida / "plotter.json").write_text(json.dumps(r, indent=2) + "\n")
        for script in ["rip.py", "rip_limites.py"]:
            executar(script, "--pdf", origem, "--plotter", giro, "--saida", saida)
if grupo("gs"):
    with tempfile.TemporaryDirectory() as tmp:
        raiz = Path(tmp)
        shutil.copyfile(origem, raiz / origem.name)
        shutil.copytree(r04 / "dados", raiz / "dados")
        (raiz / "testes").mkdir()
        a4 = next((r07 / "folhas").glob("*A4*pdf"))
        shutil.copyfile(a4, raiz / "testes" / a4.name)
        executar("rotas_gs.py", "--raiz", raiz, "--destino", saida)
if grupo("leitor"):
    import teste_leitor

    teste_leitor.R = r08
    sys.path.insert(0, str(r04 / "testes"))
    teste_leitor.teste(saida, False, a.cinza)
if grupo("geometria") and (a.cinza or a.tiff):
    executar("alvos.py", a.cinza or a.tiff, "--pdf", origem, "--saida", saida)
if grupo("faixas") and a.tiff:
    executar("faixas.py", a.tiff, origem, "--saida", saida)
