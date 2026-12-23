"""Confere os registros de cor da R08, sem carregar a biblioteca x86."""

from pathlib import Path
import argparse, json, csv, hashlib
from collections import Counter

raiz = Path(__file__).resolve().parent
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--r07", type=Path, default=raiz.parents[2] / "R07")
p.add_argument("--resultados", type=Path, default=raiz)
p.add_argument("--centros", type=Path, default=raiz.parent / "identificacao" / "centros.csv")
p.add_argument("--exportar", action="store_true")
a = p.parse_args()
r = a.r07
dest = a.resultados


def ler(p):
    return json.loads(p.read_text())


def csv_ler(p):
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def resumo(itens):
    return dict(Counter(z["etapa"] for z in itens))


def id_caso(v):
    return int(v["ppi"]), v["caso"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


origem = ler(dest / "origem.json")
assert origem["sha256_pdf"] == "2af4aca94c16b14668b2563de621c2ff0f09f37929595e337fe05879216cf966"
assert sha(a.centros) == origem["sha256_centros"]
linhas = []
final = {}
for grupo, ppis in [("cadeia", [200, 300, 400, 600, 1200]), ("ampliada", [200, 600])]:
    novos = []
    if grupo == "cadeia":
        anteriores = [v for ppi in ppis for v in ler(r / "checagens" / f"cadeia_{ppi}.json")]
        ref_nome = "R07"
    else:
        anteriores = ler(r / "cor" / "ensaios.json")
        ref_nome = "R04"
    mapa = {id_caso(v): v for v in anteriores}
    for ppi in ppis:
        casos = ler(dest / f"{grupo}_{ppi}.json")
        assert len(casos) == (9 if grupo == "cadeia" else (98 if ppi == 200 else 27))
        campos = csv_ler(dest / f"{grupo}_{ppi}_campos.csv")
        cont = Counter(id_caso(t) for t in campos)
        assert all(x == 288 for x in cont.values())
        for v in casos:
            assert v["ppi"] == ppi and v["sha256_pdf"] == origem["sha256_pdf"]
            ant = mapa[id_caso(v)]
            assert ant["parametros"] == v["parametros"]
            ver = v["verificacao"] or {}
            assert (id_caso(v) in cont) == (ver.get("usados") == 108)
            if v["etapa"] == "fim_cor":
                assert (
                    ver["usados"] == 108
                    and ver["campos"] == 288
                    and v["codigo"] == "0x0"
                    and ver["ale"] <= 20
                )
            else:
                assert (
                    v["codigo"]
                    == {
                        "media_108": "0x80370212",
                        "deteccao_1": "0x8037020b",
                        "deteccao_2": "0x8037020b",
                    }[v["etapa"]]
                )
            if grupo == "cadeia":
                assert ant["hash_entrada"] == v["hash_entrada"]
                for key in ["calibracao", "verificacao", "etapa", "codigo", "resultado"]:
                    assert ant[key] == v[key], (id_caso(v), key)
            linhas.append(
                [
                    grupo,
                    ppi,
                    v["caso"],
                    v["etapa"],
                    v["codigo"],
                    ver.get("ale"),
                    ver.get("media00_288"),
                    ver.get("max00"),
                    ver.get("campos_acima_10"),
                    ref_nome,
                    ant["etapa"],
                ]
            )
        novos.extend(casos)
    assert len(novos) == len(mapa) == len(set(map(id_caso, novos)))
    ganhos = sum(z["etapa"] == "fim_cor" and mapa[id_caso(z)]["etapa"] != "fim_cor" for z in novos)
    perdas = sum(z["etapa"] != "fim_cor" and mapa[id_caso(z)]["etapa"] == "fim_cor" for z in novos)
    final[grupo] = dict(
        total=len(novos),
        etapas=resumo(novos),
        por_ppi={k: resumo([z for z in novos if z["ppi"] == k]) for k in ppis},
        comparacao=ref_nome,
        ganhos=ganhos,
        perdas=perdas,
    )
assert final["cadeia"]["etapas"] == {"fim_cor": 40, "deteccao_1": 5}
assert final["ampliada"]["etapas"] == {"fim_cor": 93, "deteccao_1": 21, "deteccao_2": 2, "media_108": 9}
assert final["ampliada"]["ganhos"] == 19 and final["ampliada"]["perdas"] == 0
cal = ler(dest / "calibracao.json")
assert len(cal["passagens"]) == 5 and len(cal["controles"]) == 2
assert [v["retorno_eax"] for v in cal["controles"]] == ["0x2", "0x2"]
mat = ler(dest / "matrizes.json")
for v in cal["passagens"]:
    assert v["calibracao"]["set_0"] == v["calibracao"]["set_1"] == mat[str(v["ppi"])]
    assert v["verificacao"]["retorno_eax"] == "0x0"
dec = ler(dest / "decisoes.json")
assert dec["centros"] == origem["sha256_centros"]
assert [x["ok"] for x in dec["comparador"]] == [1, 1, 0]
assert len(dec["ensaios_campos"]) == 26 and len(dec["ensaios_raster"]) == 13
assert [z["rc"] for z in dec["ensaios_raster"]] == ["0x0"] * 6 + [
    "0x8037020b",
    "0x80370212",
    "0x8037020b",
    "0x8037020a",
    "0x84370408",
    "0x84370408",
    "0x0",
]
final["controles"] = dict(
    ajustes=len(cal["passagens"]),
    falhas_set=len(cal["controles"]),
    campos=len(dec["ensaios_campos"]),
    raster=len(dec["ensaios_raster"]),
    comparador=len(dec["comparador"]),
)
esp = csv_ler(dest / "espessura.csv")
assert len(esp) == 99
nominais = csv_ler(dest / "espessura_cadeia.csv")
assert len(nominais) == 5 and all(z["etapa"] == "fim_cor" for z in nominais)
assert nominais == csv_ler(r / "cor" / "espessura_cadeia.csv")
final["repeticao_nominal"] = 5
ant = csv_ler(r / "cor" / "espessura.csv")
assert esp == ant
final["espessura"] = {
    k: dict(
        acertos=sum(int(z["detector"]) for z in esp if z["espessura_mm"] == k),
        total=sum(z["espessura_mm"] == k for z in esp),
    )
    for k in ("0.5", "0.75", "1.0")
}
mol = csv_ler(dest / "moldura.csv")
assert len(mol) == 36
final["moldura"] = {
    k: dict(
        acertos=sum(int(z["retorno"]) for z in mol if z["ppi"] == k),
        total=sum(z["ppi"] == k for z in mol),
    )
    for k in ("200", "600", "1200")
}
print(json.dumps(final, indent=2))
if a.exportar:
    (dest / "resumo.json").write_text(json.dumps(final, indent=2) + "\n")
    with (dest / "resumo.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "serie",
                "ppi",
                "caso",
                "etapa",
                "codigo",
                "media76_108",
                "media00_288",
                "max00",
                "campos_acima_10",
                "referencia",
                "etapa_anterior",
            ]
        )
        w.writerows(linhas)
