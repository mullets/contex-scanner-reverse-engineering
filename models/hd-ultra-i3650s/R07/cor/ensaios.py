"""Sensibilidade do ajuste e da verificação de cor no Worker 5.7.4. Execução isolada da máquina."""

import os, sys, csv, json, argparse, hashlib, gc
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

R06 = Path(os.environ.get("CAMP_R06", Path(__file__).resolve().parents[1] / "r06")).resolve()
os.environ["CAMP_R05"] = str(R06 / "r05")
sys.path.insert(0, str(R06 / "cor"))
from cor import UC_HOOK_CODE, Passagem, OBJ, R05, entradas, rgb, linear, corrigido, fitz, ler_kit
from calibrar import Calibrar
from conferir_de00 import de00


def resumo(c):
    # As duas tabelas do objeto de cor são preservadas até o retorno do método.
    assert c.val(OBJ + 0x1B8) == 288

    def buscar(off):
        p = c.val(OBJ + off)
        nomes = [c.s(p + 56 * i + 44).decode() for i in range(288)]
        lab = np.frombuffer(c.r(p, 56 * 288), dtype="<f4").reshape(288, 14)[:, 6:9].astype(float)
        return nomes, lab

    nomes, lidos = buscar(0x1B0)
    _, ref = buscar(0x1B4)
    usados = np.array([n in c.medidos for n in nomes])
    assert usados.sum() == 108 and len(set(nomes)) == 288
    d76 = np.linalg.norm(lidos - ref, axis=1)
    assert np.max(abs(d76[usados] - np.array(list(c.medidos.values())))) < 0.0001
    d00 = de00(ref, lidos)
    return dict(
        media76_288=float(d76.mean()),
        media00_288=float(d00.mean()),
        p95_00=float(np.percentile(d00, 95)),
        max00=float(d00.max()),
        pior=nomes[d00.argmax()],
        media00_108=float(d00[usados].mean()),
        media00_180=float(d00[~usados].mean()),
        media00_gs=float(d00[-24:].mean()),
        campos_acima_5=int((d00 > 5).sum()),
        campos_acima_10=int((d00 > 10).sum()),
    ), [[nome, int(usa), float(x), float(y)] for nome, usa, x, y in zip(nomes, usados, d76, d00)]


def recorte(livro, ppi):
    return linear(rgb(livro, ppi))


ERROS_MOLDURA = {
    0x10129C47: "esquerda_ausente",
    0x10129D39: "esquerda_sem_topo",
    0x10129E01: "esquerda_sem_base",
    0x10129EA2: "esquerda_curta",
    0x10129F6E: "direita_ausente",
    0x1012A01A: "direita_sem_topo",
    0x1012A0D6: "direita_sem_base",
    0x1012A185: "direita_curta",
    0x1012A290: "superior_ausente",
    0x1012A335: "superior_sem_esquerda",
    0x1012A386: "superior_sem_direita",
    0x1012A3C1: "superior_curta",
    0x1012A444: "inferior_ausente",
    0x1012A49E: "inferior_sem_esquerda",
    0x1012A4F2: "inferior_sem_direita",
    0x1012A52B: "inferior_curta",
}


def instrumentar(c):
    # Os textos nativos reutilizam algumas legendas. O endereço distingue os lados.
    for a in ERROS_MOLDURA:
        c.u.hook_add(UC_HOOK_CODE, c.evento, begin=a, end=a)


def vetor(livro, base, ppi, p):
    if not any(k in p for k in ("escala", "angulo", "fase_px")):
        return base
    # Nova rasterização da geometria do PDF, sem interpolar uma imagem já amostrada.
    cx, cy = np.array([19.1 + 203.2 / 2, 50.8 + 177.8 / 2]) * 72 / 25.4
    z = ppi / 72
    f = p.get("escala", 1) * z
    ang = np.deg2rad(p.get("angulo", 0))
    a, b = float(f * np.cos(ang)), float(f * np.sin(ang))
    dx, dy = p.get("fase_px", [0, 0])
    m = fitz.Matrix(a, b, -b, a, cx * z - cx * a + cy * b + dx, cy * z - cx * b - cy * a + dy)
    x, y = np.floor(np.array([19.1, 50.8]) * ppi / 25.4 + 1e-6).astype(int)
    h, w = base.shape[:2]
    alvo = fitz.Rect(int(x - 1), int(y - 1), int(x + w + 1), int(y + h + 1))
    pix = livro[0].get_pixmap(matrix=m, clip=alvo * ~m, colorspace=fitz.csRGB)
    janela = np.frombuffer(pix.samples, dtype="u1").reshape(pix.height, pix.width, 3)
    ox, oy = x - pix.x, y - pix.y
    assert ox >= 0 and oy >= 0 and ox + w <= pix.width and oy + h <= pix.height
    return linear(janela[oy : oy + h, ox : ox + w])


def modelo(a, ppi, p):
    if "falha_local_mm" in p:
        x0, x1 = p["falha_local_mm"]
        a = a.copy()
        a[
            round((70 - 50.8) * ppi / 25.4) : round((148 - 50.8) * ppi / 25.4),
            round((x0 - 19.1) * ppi / 25.4) : round((x1 - 19.1) * ppi / 25.4),
        ] = 255
    if "sigma_mm" in p:
        a = np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(p["sigma_mm"] * ppi / 25.4)))
    if "faixa_mm" in p:
        x0, x1 = p["faixa_mm"]
        a = a.copy()
        a[:, round((x0 - 19.1) * ppi / 25.4) : round((x1 - 19.1) * ppi / 25.4)] = 255
    if any(k in p for k in ("branco", "preto", "expoente", "ganho", "saturacao")):
        p0, p1 = p.get("preto", 0), p.get("branco", 255)
        curva = p0 + (p1 - p0) * (np.arange(256) / 255) ** p.get("expoente", 1)
        out = np.empty_like(a)
        for i in range(0, len(a), 64):
            x = curva[a[i : i + 64]] * p.get("ganho", 1)
            if "saturacao" in p:
                y = x @ [0.2126, 0.7152, 0.0722]
                x = y[..., None] + p["saturacao"] * (x - y[..., None])
            out[i : i + 64] = np.clip(np.rint(x), 0, 255)
        a = out
    return a


def dados(r, im):
    borda = next((ERROS_MOLDURA[int(e, 16)] for e in r["eventos"] if int(e, 16) in ERROS_MOLDURA), None)
    return dict(
        moldura=borda,
        eax=r["retorno_eax"],
        carta=r["carta"],
        campos=r["campos"],
        usados=r["usados"],
        ale=r["ale"],
        sha256_pixels=hashlib.sha256(im).hexdigest(),
        eventos=r["eventos"],
    )


def executar(img, tab, im, ppi, nome, params, segunda=None, fornecida=False):
    c = Calibrar(img, tab, ppi)
    instrumentar(c)
    r = c.testar(im, ppi, None)
    a = dados(r, im)
    reg = dict(
        caso=nome,
        ppi=ppi,
        origem="arquivo_externo" if fornecida else "PDF_R04",
        parametros=params,
        calibracao=a,
        verificacao=None,
        etapa="calibracao",
        resultado="erro",
        codigo=a["eax"],
    )
    if a["eax"] != "0x0":
        if a["carta"] == 0:
            reg["etapa"] = "deteccao_1"
        return reg, []
    assert a["campos"] == 288 and len(c.gravacoes) == 2 and len(c.erros) == 288
    m = c.gravacoes[1].copy()
    if not np.isfinite(m).all() or not np.isfinite(c.erros).all():
        reg.update(etapa="matriz_nao_finita", resultado="inconclusivo", codigo=None)
        return reg, []
    assert np.array_equal(m, c.gravacoes[0])
    a.update(
        matriz=m.tolist(),
        media00_ajuste=float(np.mean(c.erros)),
        max00_ajuste=float(np.max(c.erros)),
        condicao=float(np.linalg.cond(m)) if np.isfinite(np.linalg.cond(m)) else None,
    )
    del c
    gc.collect()
    if segunda is None:
        leitura = corrigido(im, m)
        reg["segunda"] = "mesma_imagem_com_matriz"
    elif fornecida:
        leitura = segunda
        reg["segunda"] = "arquivo_externo_sem_reaplicar_matriz"
    else:
        leitura = corrigido(segunda, m)
        reg["segunda"] = "alteracao_entre_passagens_com_matriz"
    v = Passagem(img, tab)
    instrumentar(v)
    rv = v.testar(leitura, ppi, m)
    b = dados(rv, leitura)
    reg.update(verificacao=b, resultado="erro", etapa="verificacao", codigo=b["eax"])
    linhas = []
    if b["usados"] == 108:
        metricas, linhas = resumo(v)
        b.update(metricas)
    if b["carta"] == 0:
        reg["etapa"] = "deteccao_2"
    elif b["eax"] == "0x80370212":
        reg["etapa"] = "media_108"
    elif b["eax"] == "0x84370408":
        reg["etapa"] = "matriz_identidade"
    elif b["eax"] == "0x0":
        assert b["usados"] == 108 and b["ale"] <= 20 and "0x1014b827" in b["eventos"]
        reg.update(etapa="fim_cor", resultado="passou")
    del v
    gc.collect()
    return reg, linhas


def casos():
    yield "base", {}
    for campo, valores in [
        ("preto", [1, 2, 3, 4, 5, 10, 20]),
        ("branco", [240, 225, 210, 190, 170, 150, 125, 100, 90, 85, 80]),
        ("expoente", [0.7, 0.85, 0.9, 0.95, 0.98, 1.1, 1.2, 1.4, 1.6, 1.65, 1.67, 1.68, 1.7, 1.8, 2.0]),
        (
            "ganho",
            [
                [1, 0.98, 0.9],
                [1, 0.95, 0.8],
                [1, 0.9, 0.65],
                [1, 0.8, 0.45],
                [0.7, 1, 0.8],
                [0.5, 1, 0.6],
            ],
        ),
        ("saturacao", [0.9, 0.75, 0.5, 0.25, 0.1, 0.05, 1.25, 1.5]),
        ("escala", [0.90, 0.94, 0.95, 0.96, 0.97, 0.98, 0.99, 1.01, 1.02, 1.03, 1.04, 1.05, 1.06, 1.10]),
        ("angulo", [0.25, 0.5, 1, 2, 3]),
        ("sigma_mm", [0.02, 0.04, 0.06, 0.08, 0.1, 0.2, 0.4, 0.6, 1.0, 1.5]),
        ("fase_px", [[0, 0], [0.25, 0], [0.5, 0], [0.75, 0], [0, 0.5], [0.5, 0.5]]),
        ("falha_local_mm", [[126, 133], [126, 146], [67, 77]]),
        ("faixa_mm", [[126, 133], [126, 146], [67, 77]]),
    ]:
        for v in valores:
            yield campo + "_" + ("_".join(map(str, v)) if isinstance(v, list) else str(v)), {campo: v}
    yield "combinado_leve", dict(
        preto=1, branco=240, ganho=[1, 0.99, 0.96], saturacao=0.90, expoente=1.05
    )
    yield "combinado_A", dict(
        preto=3,
        branco=240,
        ganho=[1, 0.99, 0.96],
        saturacao=0.90,
        expoente=1.05,
        escala=0.995,
        sigma_mm=0.15,
    )
    yield "combinado_B", dict(
        preto=8,
        branco=225,
        ganho=[1, 0.98, 0.92],
        saturacao=0.80,
        expoente=1.10,
        escala=0.98,
        sigma_mm=0.30,
    )
    yield "combinado_C", dict(
        preto=14,
        branco=205,
        ganho=[1, 0.95, 0.85],
        saturacao=0.65,
        expoente=1.20,
        escala=0.96,
        sigma_mm=0.50,
    )
    for item in [
        dict(preto=20),
        dict(expoente=1.8),
        dict(saturacao=0.4),
        dict(falha_local_mm=[126, 146]),
        dict(sigma_mm=1.5),
    ]:
        yield "apenas_2_" + next(iter(item)), item


def main(dll, out):
    img, tab, _ = entradas(dll)
    livro = fitz.open(
        stream=ler_kit(R05 / "entradas" / "CAMP_HD_Ultra_Full_Calibration_R04B.zip")[0], filetype="pdf"
    )
    out.mkdir(parents=True, exist_ok=True)
    registros = []
    campos = []
    for ppi in [200, 600]:
        base = recorte(livro, ppi)
        for nome, params in casos():
            if ppi == 600 and nome not in [
                "base",
                "preto_1",
                "preto_2",
                "preto_3",
                "preto_4",
                "preto_5",
                "preto_10",
                "branco_125",
                "expoente_0.9",
                "expoente_1.4",
                "expoente_1.6",
                "expoente_1.7",
                "saturacao_0.5",
                "ganho_1_0.95_0.8",
                "escala_0.95",
                "escala_0.99",
                "escala_1.01",
                "angulo_0.25",
                "sigma_mm_0.04",
                "sigma_mm_0.1",
                "sigma_mm_0.2",
                "falha_local_mm_126_146",
                "combinado_leve",
                "combinado_A",
                "combinado_B",
                "combinado_C",
                "apenas_2_falha_local_mm",
            ]:
                continue
            x = modelo(vetor(livro, base, ppi, params), ppi, params)
            troca = nome.startswith("apenas_2_")
            print(ppi, nome, end=" ", flush=True)
            r, t = executar(img, tab, base if troca else x, ppi, nome, params, x if troca else None)
            registros.append(r)
            campos.extend([[ppi, nome, *a] for a in t])
            v = r["verificacao"] or {}
            print(
                r["etapa"],
                r["calibracao"]["ale"],
                v.get("ale"),
                v.get("media00_288"),
                v.get("p95_00"),
                v.get("max00"),
                flush=True,
            )
            (out / "ensaios.json").write_text(json.dumps(registros, allow_nan=False, indent=2) + "\n")
    with (out / "campos.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ppi", "caso", "campo", "usado", "dE76", "dE00"])
        w.writerows(campos)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dll", type=Path)
    p.add_argument("saida", type=Path)
    a = p.parse_args()
    main(a.dll, a.saida)
