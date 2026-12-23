"""Checagem offline dos resultados arquivados, sem precisar dos binários da Contex."""

from pathlib import Path
from collections import Counter
import hashlib, csv, json

r = Path(__file__).resolve().parent


def ler(caminho):
    return json.loads((r / caminho).read_text())


def validar():
    pdfs = ler("checagens/pdfs.json")
    assert len(pdfs) == 3
    for fn, data in pdfs.items():
        assert hashlib.sha256((r / "folhas" / fn).read_bytes()).hexdigest() == data["sha256"]
    info = next(v for k, v in pdfs.items() if "Full" in k)
    assert info["codigo"] == dict(retorno=0, IT8="R220702.it8", celulas=800, erros=0)
    al = ler("checagens/alinhar.json")
    assert al["sha256_pdf"] == info["sha256"] and al["retorno"] == "0x0"
    assert al["leituras"] == al["emendas_validas_em_todas"] == 475
    assert al["ultima"]["amplitude_y"] < 0.095
    assert len((r / "checagens/assimetrico.csv").read_text().splitlines()) == 476
    print("Identificação e alinhamento conferidos.")
    for nome, rc, n in [
        ("base-1200", 0, 60),
        ("base-600", 0, 60),
        ("sem_preto", 0, 60),
        ("linear", 0, 60),
        ("linear_zero", 0, 60),
        ("linear_sem_preto", 0, 60),
        ("falha_rgb", 0x843703DE, 0),
        ("erro_leitura", 0x1234, 0),
        ("erro_preto", 0x1234, 0),
        ("falha_perfil", 0x1234, 7),
    ]:
        j = ler("basico/ciclos/" + nome + ".json")
        assert (
            int(j["retorno"], 16) == rc and len(j["transferencias"]) == n and j["sha_pdf"] == info["sha256"]
        )
        if n == 60:
            assert len(j["perfis"]) == 12 and j["linhas"] == [j["ppi"] * 2, j["ppi"]] * 2
            assert [e[:3] for e in j["transferencias"]] == [
                [p[0],cam,3 if p[1]==4 else p[1]] for p in j["perfis"] for cam in range(5)
            ]
    print("Dez ciclos da tarefa básica conferidos.")
    pares = {
        (int(z["ppi"]), z["caso"], z["espessura_mm"]): z
        for z in csv.DictReader((r / "cor/espessura.csv").open())
    }
    cnt = Counter()
    for ppi in [200, 300, 400, 600, 1200]:
        condicoes = ler(f"checagens/cadeia_{ppi}.json")
        assert len({j["caso"] for j in condicoes}) == len(condicoes) == 9
        for a in condicoes:
            nome = a["caso"]
            x, y = [pares[ppi, nome, t] for t in ("0.5", "0.75")]
            cnt[x["detector"], y["detector"]] += 1
            assert (
                info["casos"][str(ppi) + "_" + nome]
                == y["sha256_pixels"]
                == a["hash_entrada"]
                == a["calibracao"]["sha256_pixels"]
            )
            assert y["detector"] == str(a["calibracao"]["carta"])
            if nome == "preto_10":
                assert a["etapa"] == "deteccao_1" and a["codigo"] == "0x8037020b"
            else:
                assert (
                    a["etapa"] == "fim_cor"
                    and a["codigo"] == "0x0"
                    and a["verificacao"]["usados"] == 108
                    and a["verificacao"]["ale"] <= 20
                )
    assert cnt == {("1", "1"): 28, ("0", "1"): 12, ("0", "0"): 5}
    a = ler("checagens/a4_digital/externa.json")
    assert a["codigo"] == "0x0" and abs(a["verificacao"]["ale"] - 1.53226) < 1e-5
    print("45 pares do detector, 45 ensaios de cor da R07 e recorte A4 digital conferidos.")


if __name__ == "__main__":
    validar()
