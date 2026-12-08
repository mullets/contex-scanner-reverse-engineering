#!/usr/bin/env python3
"""
analisa_partidas.py - compara partidas boas e ruins gravadas pelo registra_partidas.py

Uso:
    python3 analisa_partidas.py capturas/2026-12-08
    python3 analisa_partidas.py capturas/2026-12-08 --janela-ms 150 --sem-graficos

Le partidas.csv (coluna "resultado": boa / ruim / ?) e os arquivos Pxxx.csv.
Para cada trilho de cada partida calcula:
  nivel_subida_mV  nivel logo depois da subida (mediana de t90+50 ms a t90+500 ms);
               e a referencia das porcentagens abaixo
  final_mV     nivel no fim da captura (mediana dos ultimos 20 %, ~5-7 s depois)
  t10/t50/t90  instante (ms, relativo ao disparo) em que cruzou 10/50/90 % do nivel
  t10_90_ms    tempo de subida
  recuo_mV     maior "volta para tras" durante a subida (0 = monotonica)
  tentativas   quantas vezes subiu acima de 10 % e voltou abaixo de 5 % antes de firmar
               (2 ou mais = soluco / dente de serra / pulso antes da subida)
  overshoot    pico acima do final logo apos a subida (mV e %)
  pico_mV      maior valor da captura inteira (compare com a OVP: 5,75 V no 5 V, 3,6 V no 3,3 V)
  queda        menor valor depois de firmar (99 % do nivel; 97 % se nao chegar) (mV, %, instante)
  n_quedas95   quantas vezes desceu abaixo de 95 % do final depois de firmar
  ruido_mV     desvio padrao no regime (so baixa frequencia, ver limites do ESP32)
E por partida: ordem de subida (por t50) e atraso de cada trilho em relacao ao 5V3.

Saidas na mesma pasta:
  metricas.csv          uma linha por partida x trilho
  comparacao.txt        tabela boas x ruins, com as metricas que separam os grupos
  curvas_subida.png     subida (janela curta), um painel por trilho
  curvas_completas.png  janela inteira (~7 s), um painel por trilho

Requer numpy; matplotlib e opcional (sem ele, nao gera os PNG).
"""
import argparse
import csv
import os
import re
import sys

import numpy as np


# ------------------------------------------------------------------ leitura
def le_captura(caminho):
    meta, canais, nominal, fator = {}, [], {}, {}
    linhas_dados = []
    cabecalho = None
    with open(caminho, encoding="utf-8") as f:
        for l in f:
            l = l.strip()
            if not l:
                continue
            if l.startswith("#"):
                if l.startswith("#CANAIS"):
                    for item in l.split(None, 1)[1].split(";"):
                        p = item.split(":")
                        canais.append(p[0])
                        fator[p[0]] = float(p[2])
                        nominal[p[0]] = float(p[4])
                elif l.startswith("#INICIO_CAPTURA") or l.startswith("#CONFIG"):
                    meta.update(dict(re.findall(r"(\w+)=(\S+)", l)))
                elif " " in l:
                    k, v = l[1:].split(" ", 1)
                    meta[k] = v
                continue
            if cabecalho is None:
                cabecalho = l.split(",")
                continue
            linhas_dados.append(l)
    dados = np.genfromtxt(linhas_dados, delimiter=",", dtype=float)
    if dados.ndim == 1:
        dados = dados.reshape(1, -1)
    t = dados[:, 0]
    v = {nome: dados[:, cabecalho.index(nome)] for nome in canais}
    return {"meta": meta, "canais": canais, "nominal": nominal, "fator": fator, "t": t, "v": v}


def le_indice(pasta):
    caminho = os.path.join(pasta, "partidas.csv")
    with open(caminho, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ------------------------------------------------------------------ metricas
def cruza(t, v, nivel, inicio=0):
    """Primeiro instante (interpolado) em que v >= nivel, a partir do indice inicio."""
    idx = np.nonzero(v[inicio:] >= nivel)[0]
    if len(idx) == 0:
        return None, None
    i = inicio + idx[0]
    if i == 0:
        return t[0], 0
    t0, t1, v0, v1 = t[i - 1], t[i], v[i - 1], v[i]
    if v1 == v0:
        return t1, i
    return t0 + (nivel - v0) * (t1 - t0) / (v1 - v0), i


def mediana3(v):
    if len(v) < 3:
        return v.copy()
    w = np.stack([np.r_[v[0], v[:-1]], v, np.r_[v[1:], v[-1]]])
    return np.median(w, axis=0)


def suaviza(v):
    """mediana de 3 (tira picos de 1 amostra) e media movel de 5 (~1 ms na fase rapida)."""
    vs = mediana3(v)
    if len(vs) >= 5:
        vs = np.convolve(np.r_[vs[:2][::-1], vs, vs[-2:][::-1]], np.ones(5) / 5, mode="valid")
    return vs


def metricas(t, v, nominal):
    m = {"subiu": False}
    n = len(v)
    cauda = v[int(n * 0.8):]
    regime = float(np.median(cauda))
    m["final_mV"] = regime                   # nivel no fim da captura (placa ja puxando corrente)
    m["pico_mV"] = float(np.max(v))
    if regime < 0.3 * nominal:
        return m
    m["subiu"] = True
    vs = suaviza(v)

    # tentativas: subidas acima de 10 % seguidas de volta abaixo de 5 %
    acima = False
    tentativas = 0
    ultimo_inicio = 0
    for i, x in enumerate(vs):
        if not acima and x >= 0.10 * regime:
            acima = True
            tentativas += 1
            ultimo_inicio = i
        elif acima and x < 0.05 * regime:
            acima = False
    m["tentativas"] = tentativas
    ini = max(ultimo_inicio - 2, 0)          # mede a subida que deu certo (a ultima)

    # nivel de referencia da subida: mediana de t90+50 ms a t90+500 ms
    final = regime
    t90p, _ = cruza(t, vs, 0.90 * regime, ini)
    if t90p is not None:
        jan = (t >= t90p + 50) & (t <= t90p + 500)
        if np.sum(jan) >= 10:
            final = float(np.median(v[jan]))
    m["nivel_subida_mV"] = final

    t10, i10 = cruza(t, vs, 0.10 * final, ini)
    t50, _ = cruza(t, vs, 0.50 * final, ini)
    t90, i90 = cruza(t, vs, 0.90 * final, ini)
    m["t10_ms"], m["t50_ms"], m["t90_ms"] = t10, t50, t90
    m["t10_90_ms"] = (t90 - t10) if (t10 is not None and t90 is not None) else None

    # recuo durante a subida (monotonicidade), entre 10 % e 90 %
    recuo = 0.0
    if i10 is not None and i90 is not None and i90 > i10:
        trecho = vs[i10:i90 + 1]
        recuo = float(np.max(np.maximum.accumulate(trecho) - trecho))
    m["recuo_mV"] = recuo

    # overshoot: pico ate 200 ms depois do t90
    if t90 is not None:
        janela = (t >= t90) & (t <= t90 + 200)
        pico = float(np.max(vs[janela])) if np.any(janela) else final
    else:
        pico = final
    m["overshoot_mV"] = max(pico - final, 0.0)
    m["overshoot_pct"] = 100 * m["overshoot_mV"] / final

    # queda depois de firmar (97 %)
    _, i97 = cruza(t, vs, 0.99 * final, ini)    # "firmou" = chegou a 99 % (cai para 97 % se nunca chegar)
    if i97 is None:
        _, i97 = cruza(t, vs, 0.97 * final, ini)
    if i97 is not None:
        resto = vs[i97:]
        j = int(np.argmin(resto))
        m["queda_min_mV"] = float(resto[j])
        m["queda_mV"] = final - float(resto[j])
        m["queda_pct"] = 100 * m["queda_mV"] / final
        m["queda_t_ms"] = float(t[i97 + j])
        abaixo = resto < 0.95 * final
        m["n_quedas95"] = int(np.sum(abaixo[1:] & ~abaixo[:-1]) + (1 if abaixo[0] else 0))
    else:
        m.update({"queda_min_mV": None, "queda_mV": 0.0, "queda_pct": 0.0, "queda_t_ms": None, "n_quedas95": 0})
    m["ruido_mV"] = float(np.std(cauda))
    return m


# ------------------------------------------------------------------ comparacao
# diferenca minima que conta como real (abaixo disso e ruido/resolucao do ESP32)
MIN_DIF = {"t50_ms": 0.5, "t10_90_ms": 0.5, "atraso_5V3_ms": 0.5, "tentativas": 1, "n_quedas95": 1,
           "overshoot_pct": 1.0, "queda_pct": 1.0}
MIN_DIF_FRAC_NOMINAL = {"final_mV": 0.01, "nivel_subida_mV": 0.01, "pico_mV": 0.01, "recuo_mV": 0.01, "ruido_mV": 0.003}

METRICAS_COMPARA = ["nivel_subida_mV", "final_mV", "t50_ms", "t10_90_ms", "recuo_mV", "tentativas", "overshoot_pct",
                    "pico_mV", "queda_pct", "n_quedas95", "ruido_mV", "atraso_5V3_ms"]


def resume_grupo(valores):
    x = np.array([v for v in valores if v is not None and not (isinstance(v, float) and np.isnan(v))], dtype=float)
    if len(x) == 0:
        return None
    return {"n": len(x), "med": float(np.median(x)), "min": float(np.min(x)), "max": float(np.max(x))}


def compara(linhas):
    """linhas = lista de dicts (uma por partida x trilho). Retorna texto."""
    trilhos = []
    for l in linhas:
        if l["trilho"] not in trilhos:
            trilhos.append(l["trilho"])
    saida = []
    destaques = []
    for tr in trilhos:
        saida.append("\n== %s ==" % tr)
        saida.append("%-14s %-30s %-30s %s" % ("metrica", "boas: mediana [min..max] (n)", "ruins: mediana [min..max] (n)", "leitura"))
        for met in METRICAS_COMPARA:
            b = resume_grupo([l.get(met) for l in linhas if l["trilho"] == tr and l["resultado"] == "boa"])
            r = resume_grupo([l.get(met) for l in linhas if l["trilho"] == tr and l["resultado"] == "ruim"])
            if b is None and r is None:
                continue
            fmt = lambda g: "-" if g is None else "%.1f [%.1f..%.1f] (%d)" % (g["med"], g["min"], g["max"], g["n"])
            leitura = ""
            nom = next((l["nominal"] for l in linhas if l["trilho"] == tr), 1.0)
            minimo = MIN_DIF.get(met, MIN_DIF_FRAC_NOMINAL.get(met, 0) * nom)
            if b and r and abs(b["med"] - r["med"]) < minimo:
                leitura = "igual (dif. < %.3g, abaixo da resolucao)" % minimo
            elif b and r:
                if b["max"] < r["min"] or r["max"] < b["min"]:
                    leitura = "SEPARA (faixas nao se cruzam)"
                    destaques.append("%s %s: boas %s x ruins %s" % (tr, met, fmt(b), fmt(r)))
                else:
                    escala = max(b["max"] - b["min"], r["max"] - r["min"], 1e-9)
                    if abs(b["med"] - r["med"]) > 0.5 * escala:
                        leitura = "difere (faixas se cruzam)"
                if min(b["n"], r["n"]) < 3:
                    leitura += " [poucas amostras]"
            saida.append("%-14s %-30s %-30s %s" % (met, fmt(b), fmt(r), leitura))
    return destaques, "\n".join(saida)


def ordem_texto(ms):
    validos = [(v, k) for k, v in ms.items() if v is not None]
    return "<".join(k for _, k in sorted(validos))


# ------------------------------------------------------------------ graficos
COR = {"boa": "#257de0", "ruim": "#f47230", "?": "#9c9c9c", "": "#9c9c9c"}
ESTILO = {"boa": "-", "ruim": "--", "?": ":", "": ":"}


def graficos(pasta, caps, janela_ms):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("(matplotlib ausente: sem graficos. sudo apt install python3-matplotlib)")
        return []
    trilhos = []
    for c in caps:
        for nome in c["cap"]["canais"]:
            if nome not in trilhos:
                trilhos.append(nome)
    arquivos = []
    for nome_png, xlim in (("curvas_subida.png", (-0.5 * janela_ms, janela_ms)), ("curvas_completas.png", None)):
        fig, eixos = plt.subplots(len(trilhos), 1, figsize=(10, 2.4 * len(trilhos)), sharex=True)
        eixos = np.atleast_1d(eixos)
        for ax, tr in zip(eixos, trilhos):
            for c in caps:
                if tr not in c["cap"]["v"]:
                    continue
                res = c["resultado"]
                ax.plot(c["cap"]["t"], c["cap"]["v"][tr] / 1000.0, ESTILO.get(res, ":"), color=COR.get(res, "#9c9c9c"),
                        linewidth=1.5 if res in ("boa", "ruim") else 1.0, alpha=0.85)
            ax.set_ylabel(tr + " (V)")
            ax.grid(True, color="#e6e6e6", linewidth=0.6)
            for lado in ("top", "right"):
                ax.spines[lado].set_visible(False)
            if xlim:
                ax.set_xlim(*xlim)
        eixos[-1].set_xlabel("tempo desde o disparo (ms)")
        from matplotlib.lines import Line2D
        legenda = [Line2D([0], [0], color=COR["boa"], linestyle="-", label="partida boa"),
                   Line2D([0], [0], color=COR["ruim"], linestyle="--", label="partida ruim"),
                   Line2D([0], [0], color=COR["?"], linestyle=":", label="sem resultado")]
        eixos[0].legend(handles=legenda, loc="lower right", frameon=False, fontsize=8)
        eixos[0].set_title("Saidas da fonte na partida (%s)" % os.path.basename(os.path.normpath(pasta)), fontsize=10, loc="left")
        fig.tight_layout()
        destino = os.path.join(pasta, nome_png)
        fig.savefig(destino, dpi=120)
        plt.close(fig)
        arquivos.append(destino)
    return arquivos


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta")
    ap.add_argument("--janela-ms", type=float, default=150.0, help="largura do grafico de subida")
    ap.add_argument("--sem-graficos", action="store_true")
    ap.add_argument("--incluir-quedas", action="store_true", help="inclui capturas QUEDA (padrao: so PARTIDA/MANUAL)")
    a = ap.parse_args()

    indice = le_indice(a.pasta)
    caps, linhas = [], []
    for item in indice:
        if item["tipo"] == "QUEDA" and not a.incluir_quedas:
            continue
        caminho = os.path.join(a.pasta, item["arquivo"])
        if not os.path.exists(caminho):
            print("faltando:", caminho)
            continue
        cap = le_captura(caminho)
        res = (item.get("resultado") or "").strip()
        caps.append({"id": item["id"], "resultado": res, "cap": cap})
        t50s, por_trilho = {}, {}
        for nome in cap["canais"]:
            m = metricas(cap["t"], cap["v"][nome], cap["nominal"][nome])
            por_trilho[nome] = m
            t50s[nome] = m.get("t50_ms")
        ordem = ordem_texto(t50s)
        ref = t50s.get("5V3")
        for nome, m in por_trilho.items():
            l = {"id": item["id"], "resultado": res, "fonte": item.get("fonte", ""), "cenario": item.get("cenario", ""),
                 "desligado_s": item.get("desligado_s", ""), "trilho": nome, "ordem": ordem,
                 "nominal": cap["nominal"][nome]}
            l.update(m)
            l["atraso_5V3_ms"] = (m.get("t50_ms") - ref) if (ref is not None and m.get("t50_ms") is not None) else None
            linhas.append(l)

    if not linhas:
        print("nenhuma captura encontrada")
        return 1

    campos = ["id", "resultado", "fonte", "cenario", "desligado_s", "trilho", "subiu", "nivel_subida_mV", "final_mV", "t10_ms", "t50_ms",
              "t90_ms", "t10_90_ms", "recuo_mV", "tentativas", "overshoot_mV", "overshoot_pct", "pico_mV",
              "queda_min_mV", "queda_mV", "queda_pct", "queda_t_ms", "n_quedas95", "ruido_mV", "atraso_5V3_ms", "ordem"]
    with open(os.path.join(a.pasta, "metricas.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        for l in linhas:
            w.writerow({k: ("%.3f" % l[k] if isinstance(l.get(k), float) else l.get(k, "")) for k in campos})

    # ordem por grupo
    texto = ["Comparacao de partidas - pasta %s" % a.pasta]
    for grupo in ("boa", "ruim", "?", ""):
        ids = sorted({l["id"] for l in linhas if l["resultado"] == grupo})
        if not ids:
            continue
        ordens = {}
        for i in ids:
            o = next(l["ordem"] for l in linhas if l["id"] == i)
            ordens[o] = ordens.get(o, 0) + 1
        texto.append("%-5s n=%d  ordens de subida (t50): %s" % (grupo or "sem", len(ids),
                     ", ".join("%s x%d" % (o, n) for o, n in sorted(ordens.items(), key=lambda x: -x[1]))))
    destaques, tabela = compara(linhas)
    texto.append("\nO QUE SEPARA BOAS DE RUINS:")
    texto.extend(["  " + d for d in destaques] or ["  nada separa claramente (ou faltam partidas marcadas boa/ruim)"])
    texto.append(tabela)
    texto.append("\nLimites: o ESP32 nao ve ripple de chaveamento nem eventos < ~2 periodos de amostragem;"
                 " valores absolutos so valem depois da calibracao com multimetro (comando k).")
    relatorio = "\n".join(texto)
    with open(os.path.join(a.pasta, "comparacao.txt"), "w", encoding="utf-8") as f:
        f.write(relatorio + "\n")
    print(relatorio)
    if not a.sem_graficos:
        for g in graficos(a.pasta, caps, a.janela_ms):
            print("grafico:", g)
    return 0


if __name__ == "__main__":
    sys.exit(main())
