"""Confere os registros dos ensaios da R04 e gera um resumo em CSV."""

import argparse, json, csv, collections
from pathlib import Path
from statistics import mean


def conferir(pasta):
    with (pasta / "campos.csv").open(encoding="utf-8", newline="") as f:
        campos = collections.defaultdict(list)
        for row in csv.DictReader(f):
            campos[int(row["ppi"]), row["caso"]].append(row)
    dados = json.loads((pasta / "ensaios.json").read_text(encoding="utf-8"))
    assert len(dados) == 125
    casos = {(x["ppi"], x["caso"]): x for x in dados}
    assert len(casos) == len(dados)
    with (pasta / "resumo.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "ppi",
                "caso",
                "resultado",
                "etapa",
                "codigo",
                "motivo_moldura",
                "ale_inicial",
                "ale_verificacao",
                "media00_288",
                "p95_00",
                "max00",
                "pior",
                "campos_acima_10",
            ]
        )
        for x in dados:
            a = x["calibracao"]
            b = x["verificacao"] or {}
            grupo = campos[x["ppi"], x["caso"]]
            if b.get("ale") is not None:
                assert len(grupo) == 288
                assert abs(mean(float(y["dE76"]) for y in grupo if int(y["usado"])) - b["ale"]) < 0.0001
                assert abs(mean(float(y["dE00"]) for y in grupo) - b["media00_288"]) < 1e-8
                assert (x["resultado"] == "passou") == (b["ale"] <= 20)
            else:
                assert not grupo and x["etapa"] in ("deteccao_1", "deteccao_2")
            w.writerow(
                [
                    x["ppi"],
                    x["caso"],
                    x["resultado"],
                    x["etapa"],
                    x["codigo"],
                    a["moldura"] or b.get("moldura"),
                    a["ale"],
                    *(
                        b.get(k)
                        for k in ("ale", "media00_288", "p95_00", "max00", "pior", "campos_acima_10")
                    ),
                ]
            )
    with (pasta / "moldura.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            x = casos.get((int(row["ppi"]), row["caso"]))
            if x:
                assert x["calibracao"]["carta"] == int(row["retorno"])
                assert (x["calibracao"]["moldura"] or "") == row["erro"]
    for ppi in (200, 600):
        print(ppi, collections.Counter(x["etapa"] for x in dados if x["ppi"] == ppi))
        assert (
            casos[ppi, "base"]["verificacao"]["ale"]
            == casos[ppi, "apenas_2_falha_local_mm"]["verificacao"]["ale"]
        )
    assert (
        casos[200, "expoente_1.67"]["resultado"] == "passou"
        and casos[200, "expoente_1.68"]["etapa"] == "media_108"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pasta", type=Path)
    conferir(p.parse_args().pasta)
