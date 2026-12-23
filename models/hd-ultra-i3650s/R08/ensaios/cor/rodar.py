"""Ensaios da folha R08 por instruções x86 emuladas. As entradas derivam do PDF da R08."""

from pathlib import Path
import sys, os, json, csv, gc, argparse, hashlib

raiz = Path(__file__).resolve().parent
op = argparse.ArgumentParser(description=__doc__)
op.add_argument("dll", type=Path)
op.add_argument("pdf", type=Path)
op.add_argument("saida", type=Path)
op.add_argument("--r07", type=Path, default=raiz.parents[2] / "R07")
op.add_argument(
    "--grupo",
    choices=["principal", "ampliada", "moldura", "controles", "espessura", "nominal"],
    default="principal",
)
op.add_argument("--ppi", type=int, nargs="+")
op.add_argument("--centros", type=Path, default=raiz.parent / "identificacao" / "centros.csv")
a = op.parse_args()
r = a.r07.resolve()
os.environ["CAMP_R06"] = str(r / "r06")
sys.path.insert(0, str(r / "cor"))
from espessura import CASOS, entradas, modelo, recorte, vetor, executar, fitz
from ensaios import casos
from moldura import medir
import cor, calibrar, conferir_de00, moldura

out = a.saida
out.mkdir(parents=True, exist_ok=True)
img, tab, _ = entradas(a.dll)
pdf_bytes = a.pdf.read_bytes()
sha = hashlib.sha256(pdf_bytes).hexdigest()
if sha != "2af4aca94c16b14668b2563de621c2ff0f09f37929595e337fe05879216cf966":
    raise ValueError("Forneça a folha completa R08 com seta, no PDF original.")


def rodar(ppi, principal):
    grupo = "cadeia" if principal else "ampliada"
    arquivo = out / f"{grupo}_{ppi}.json"
    ref = json.loads((r / "cor" / "ensaios.json").read_text())
    nomes = {v["caso"] for v in ref if v["ppi"] == ppi}
    resultados = []
    with fitz.open(stream=pdf_bytes, filetype="pdf") as livro, (out / f"{grupo}_{ppi}_campos.csv").open(
        "w", newline=""
    ) as f:
        w = csv.writer(f)
        w.writerow(["ppi", "caso", "campo", "usado", "dE76", "dE00"])
        base = recorte(livro, ppi)
        for nome, param in (CASOS.items() if principal else casos()):
            if not principal and nome not in nomes:
                continue
            im = modelo(vetor(livro, base, ppi, param), ppi, param)
            so_2 = nome.startswith("apenas_2_")
            item, campos = executar(
                img, tab, base if so_2 else im, ppi, nome, param, im if so_2 else None
            )
            item.update(
                origem=a.pdf.name, sha256_pdf=sha, hash_entrada=item["calibracao"]["sha256_pixels"]
            )
            resultados.append(item)
            w.writerows([ppi, nome, *v] for v in campos)
            print(
                ppi,
                nome,
                item["etapa"],
                item["codigo"],
                (item["verificacao"] or {}).get("ale"),
                flush=True,
            )
            del im
            gc.collect()
            arquivo.write_text(
                json.dumps(resultados, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
            )
    assert len(resultados) == (9 if principal else len(nomes))


if a.grupo in ["principal", "ampliada"]:
    principal = a.grupo == "principal"
    for ppi in a.ppi or ([200, 300, 400, 600, 1200] if principal else [200, 600]):
        rodar(ppi, principal)
        gc.collect()


def abrir_alvo(caminho):
    """Os scripts históricos usam só o primeiro item da tupla para montar a janela."""
    return pdf_bytes, None, None


if a.grupo == "moldura":
    moldura.ler_kit = abrir_alvo
    moldura.main(a.dll, out / "moldura.csv")

if a.grupo == "controles":
    import io, numpy as np, contextlib

    p = r / "r06" / "perfil"
    sys.path.insert(0, str(p))
    sys.argv = [str(p / "matriz.py"), str(a.dll), "--r05", str(r / "r06" / "r05"), "--saida", str(out)]
    import matriz

    centros = a.centros.read_bytes()
    digest = hashlib.sha256(centros).hexdigest()
    casos_medidos = {}
    for z in csv.DictReader(io.StringIO(centros.decode())):
        k = (z["fonte"], int(z["ppi"]), z["rotina"])
        casos_medidos.setdefault(k, []).append([float(z[c]) for c in "RGB"])
    assert all(len(v) == 288 for v in casos_medidos.values())

    def entradas_locais(dll):
        assert dll.resolve() == a.dll.resolve()
        return img, tab, {k: np.asarray(v) for k, v in casos_medidos.items()}

    cor.ler_kit = calibrar.ler_kit = abrir_alvo
    cor.entradas = calibrar.entradas = conferir_de00.entradas = entradas_locais
    cor.CSV_SHA = digest
    ms = {}
    checks = {}
    for ppi in [200, 300, 400, 600, 1200]:
        ms[ppi], checks[ppi] = matriz.check(img, tab, centros, ppi)
    m, c = matriz.check(img, tab, centros, 600, 1)
    checks["controle_deslocado_600"] = {**c, "matriz": m}
    for nome, dados in [
        ("matrizes", ms),
        ("controles", checks),
        (
            "origem",
            dict(
                pdf=a.pdf.name,
                sha256_pdf=sha,
                sha256_centros=digest,
                sha256_dll=cor.DLL,
                sha256_it8=cor.IT8,
            ),
        ),
    ]:
        (out / (nome + ".json")).write_text(json.dumps(dados, indent=2, allow_nan=False) + "\n")
    with (out / "conferencia_de00.txt").open("w", encoding="utf-8") as f, contextlib.redirect_stdout(f):
        conferir_de00.main(a.dll, out / "campos_600.csv")
    calibrar.main(a.dll, out / "calibracao.json", out / "matrizes.json")
    cor.main(a.dll, out, out / "matrizes.json")

if a.grupo in ("espessura", "nominal"):
    import espessura

    def variante(mm):
        d = fitz.open(stream=pdf_bytes, filetype="pdf")
        ret = d[0].get_contents()
        assert len(ret) == 1
        dados = d.xref_stream(ret[0])
        original = b"n 44.75 424.75 157 105.5 re f*"
        assert dados.count(original) == 1 and b"n 45.5 425.5 155.5 104 re f*" in dados
        t = mm - 0.75
        if t:
            novo = f"n {44.75-t:g} {424.75-t:g} {157+2*t:g} {105.5+2*t:g} re f*".encode()
            d.update_stream(ret[0], dados.replace(original, novo))
        return d

    espessura.quadro = variante
    if a.grupo == "espessura":
        espessura.main(a.dll, out / "espessura.csv", "detector")
    else:
        espessura.main(a.dll, out / "espessura_cadeia.csv", "cadeia")
