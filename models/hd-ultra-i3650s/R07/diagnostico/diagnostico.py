"""Analisa SCANdump do i3650s em memória. Exibe apenas campos técnicos selecionados."""

import argparse
import collections
import datetime as dt
import json
from pathlib import Path
import re
import struct
import sys

CAMPOS = {
    "leituras": b"Number of scans (total)",
    "documento_cm": b"Total length of scanned documents (in centimeters)",
    "transporte_cm": b"Total length of document movement in the scanner (in centimeters)",
    "erros_internos": b"Number of errors",
    "gravacoes_flash": b"Number of writes to flash parameter blocks",
    "calibracoes": b"Number of calibrations",
}
LOGS = [b"SM.log", b"LastError.txt", b"ErrorLog.txt", b"CtxErrors.log"]
PADROES = {
    "texto_R04": r"(?<![a-z0-9])R04B?(?![a-z0-9])",
    "referencia_R220702": r"(?<![a-z0-9])R220702(?![a-z0-9])",
    "numero_180119": r"(?<!\d)180119(?!\d)",
    "etapa_basica": r"(?:Task)?CalibrateBasic",
    "etapa_cor": r"(?:Task)?CalibrationColor",
    "verificacao_cor": r"(?:Task)?VerifyColor",
    "erro_MAX_ALE": r"MAX_ALE\s+Exceeded",
    "erro_cabecalho_eLPF": r"WriteSFHeader\s+eLPF\s+in\s+HasCalibrationTimestampChanged\s*:\s*failed",
    "erro_SubmitSFWrites_9216": r"SubmitSFWrites,\s*asc\s*:\s*9216\b",
    "parametro_invalido_36": r"ERROR_INVALID_PARM\s*:\s*36\b",
}


def confirmar(ok):
    if not ok:
        raise ValueError("Estrutura inesperada")


def cabecalho(buf, tipo):
    m = re.match(rb"\[" + tipo + rb"\]\r?\nDataPointer= *([0-9]{1,8})\r?\n", buf)
    confirmar(m)
    pos = int(m[1])
    confirmar(m.end() <= pos <= len(buf))
    return pos, buf[m.end() : pos].splitlines()


def blocos(buf):
    pos, linhas = cabecalho(buf, b"SCANdump")
    d = {}
    for l in linhas:
        if not l.strip():
            continue
        k, t = l.rsplit(b"=", 1)
        n = int(t)
        confirmar(k and k not in d and 0 <= n <= len(buf) - pos)
        d[k] = buf[pos : pos + n]
        pos += n
    confirmar(pos == len(buf))
    return d


def texto(buf):
    if buf.startswith((b"\xff\xfe", b"\xfe\xff")):
        return buf.decode("utf-16", "replace")
    if buf and buf.count(0) > len(buf) // 4:
        enc = "utf-16-le" if buf[1::2].count(0) > buf[::2].count(0) else "utf-16-be"
        return buf.decode(enc, "replace")
    return buf.decode("utf-8-sig", "replace")


def evidencias(d):
    logs = {k: texto(d[k]) for k in LOGS if k in d}
    marcadores = {}
    for k, t in logs.items():
        encontrados = {s: len(re.findall(p, t, re.I)) for s, p in PADROES.items()}
        encontrados = {s: v for s, v in encontrados.items() if v}
        if encontrados:
            marcadores[k.decode()] = encontrados
    erros = dict(
        sorted(
            collections.Counter(
                re.findall(
                    r"(?im)^\s*Error\s*:\s*(\d{1,3}-\d{1,6})\b",
                    logs.get(b"ErrorLog.txt", ""),
                )
            ).items()
        )
    )
    cod55 = {}
    for k, t in logs.items():
        cod = collections.Counter(re.findall(r"(?<![\d-])55-\d{1,6}\b", t))
        if cod:
            cod55[k.decode()] = dict(sorted(cod.items()))
    eventos = re.split(r"(?m)^-{8,}\s*$", logs.get(b"ErrorLog.txt", ""))
    jams = sum(
        bool(
            re.search(r"(?im)^Application\s*:\s*Nextimage\b", s)
            and re.search(r"(?im)^Error\s*:\s*100-1006\b", s)
            and re.search(r"(?i)paper jam", s)
        )
        for s in eventos
    )
    return dict(
        atolamentos_nextimage=jams,
        bytes_logs={k.decode(): len(d[k]) if k in d else None for k in LOGS},
        marcadores=marcadores,
        erros=erros,
        mencoes_55=cod55,
    )


def estatisticas(st):
    confirmar(re.search(rb"(?im)^Scanner\s*:\s*HD Ultra i3650s\b", st))
    campos = {}
    for nome, label in CAMPOS.items():
        m = re.search(rb"(?m)^ *([0-9]{1,12}) *: *" + re.escape(label) + rb" *\r?$", st)
        campos[nome] = int(m[1]) if m else None
    m = re.search(
        rb"(?m)^(\d{1,2}/\d{1,2}-\d{4}_\d{1,2}:\d{1,2}:\d{1,2})\s*:\s*Time stamp of last calibration",
        st,
    )
    campos["ultima_calibracao"] = None
    if m:
        try:
            campos["ultima_calibracao"] = dt.datetime.strptime(
                m[1].decode(), "%d/%m-%Y_%H:%M:%S"
            ).isoformat()
        except ValueError:
            pass
    return campos


def medias(v, start, n):
    return [sum(v[start * 3 + j : (start + n) * 3 : 3]) / n for j in range(3)]


def candidatos(v, limite, segmentos=None):
    # O identificador de requisição pode aparecer por acaso na linha RGB.
    total = possiveis = escuros = 0
    for m in re.finditer(b"\x00\x06", v):
        if m.start() + 22 > len(v):
            continue
        total += 1
        words = struct.unpack_from(">10H", v, m.start() + 2)
        pares = list(zip(words[::2], words[1::2]))
        if all(n > 0 and start + n <= limite for start, n in pares):
            possiveis += 1
            if segmentos and all(
                max(medias(segmentos[i], start, n)) <= 50
                for i, (start, n) in enumerate(pares)
            ):
                escuros += 1
    return [total, possiveis, escuros if segmentos else None]


def perfil(v, nome):
    pos, linhas = cabecalho(v, b"Oscilloscope")
    h = dict(l.split(b"=", 1) for l in linhas if b"=" in l)
    data = dt.datetime.strptime(
        (h[b"Date"] + b" " + h[b"Time"]).decode(), "%Y-%m-%d %H:%M:%S"
    ).isoformat()
    confirmar(re.fullmatch(rb"\d{1,3}(?:\.\d{1,3}){1,3}", h[b"ProgramVersion"]))
    info = (
        h[b"ProgramVersion"].decode(),
        int(h[b"ProgramBuild"].split()[-1]),
        int(h[b"FirmwareBuild"]),
        int(h[b"Generation"]),
        int(h[b"ScannerFamily"]),
        int(h[b"CameraCount"]),
        int(h[b"ScannerWidth(1/1200)"]),
    )
    confirmar(info[-3:] == (5, 5, 50400))
    ppi = int(nome.group(3))
    rgb = not nome.group(2)
    corrigido = not nome.group(1)
    confirmar(h[b"ColorScanner"] == b"TRUE")
    confirmar(h[b"Corrected"] == (b"TRUE" if corrigido else b"FALSE"))
    confirmar(h[b"Color"] == (b"Red:Green:Blue" if rgb else b"Gray"))
    n = {600: 5368, 1200: 10736}[ppi]
    tam = n * (3 if rgb else 1)
    confirmar(
        5 * tam == int(h[b"Width"]) == len(v) - pos
        and all(int(h[b"Camera" + bytes([c]) + b"Pix"]) == tam for c in b"ABCDE")
    )
    if not rgb:
        return data, info, None
    seg = [v[pos + i * tam : pos + (i + 1) * tam] for i in range(5)]
    largura = ppi // 25
    pico = max(max(s[: 3 * largura]) for s in seg)
    escuro = max(max(medias(s, 0, largura)) for s in seg)
    centro = [int(x) for x in medias(seg[0], n // 2 - 50, 100)]
    return (
        data,
        info,
        dict(
            ppi=ppi,
            corrigido=corrigido,
            pico_inicio=pico,
            primeiro_pixel_acima_de_10=[
                next((i // 3 for i, v in enumerate(s) if v > 10), None) for s in seg
            ],
            media_max_inicio=round(escuro, 5),
            centro_A=centro,
            escuro_hipotese=escuro <= 50,
            branco_A_hipotese=min(centro) >= 50,
            assinaturas_0006=candidatos(v[pos:], n, seg),
        ),
    )


def analisar(buf):
    d = blocos(buf)
    st = d[b"Statistics.txt"]
    stats = estatisticas(st)
    # Mantém os valores de identificação apenas para evitar comparar máquinas diferentes.
    ids = tuple(
        re.search(rb"(?im)^" + k + rb"[ ]*:[ ]*([^\r\n]+)", st)
        for k in (b"SerialNumber", b"Hardware ID")
    )
    ident = tuple(m[1].strip() for m in ids) if all(ids) else None
    perfis = []
    outros = collections.Counter()
    assinaturas_cinza = 0
    for k, v in d.items():
        nome = re.fullmatch(rb"Oscil_(un)?adjust_(Gray_)?(600|1200)\.con", k)
        if nome:
            perfis.append(perfil(v, nome))
            if nome.group(2):
                assinaturas_cinza += candidatos(v, 10736)[0]
        else:
            c = candidatos(v, 10736)
            outros["assinaturas"] += c[0]
            outros["pares_nos_limites"] += c[1]
    confirmar(len(perfis) == 8 and len({p[1] for p in perfis}) == 1)
    meta = dict(
        zip(
            (
                "ws",
                "build_ws",
                "build_fw",
                "geracao",
                "familia",
                "cameras",
                "largura_1200",
            ),
            perfis[0][1],
        )
    )
    return ident, dict(
        inicio_perfis=min(p[0] for p in perfis),
        fim_perfis=max(p[0] for p in perfis),
        modelo="HD Ultra i3650s",
        versao=meta,
        estatisticas=stats,
        logs=evidencias(d),
        blocos=len(d),
        busca_fora_perfis=dict(outros),
        assinaturas_cinza=assinaturas_cinza,
        rgb=sorted(
            [p[2] for p in perfis if p[2]], key=lambda x: (x["ppi"], x["corrigido"])
        ),
    )


def comparar(ant, atual):
    a = ant["estatisticas"]
    b = atual["estatisticas"]
    delta = {k: b[k] - a[k] if None not in (a[k], b[k]) else None for k in CAMPOS}
    alteracao = (
        a["ultima_calibracao"] != b["ultima_calibracao"]
        if a["ultima_calibracao"] and b["ultima_calibracao"]
        else None
    )

    def contagens(x):
        e = collections.Counter(x["logs"]["erros"])
        for key, marcas in x["logs"]["marcadores"].items():
            e.update({key + "/" + m: n for m, n in marcas.items()})
        for key, marcas in x["logs"]["mencoes_55"].items():
            if key != "ErrorLog.txt":
                e.update({key + "/" + m: n for m, n in marcas.items()})
        return e

    x, y = contagens(ant), contagens(atual)
    return dict(
        delta=delta,
        mudou_data_calibracao=alteracao,
        aumentos=dict(y - x),
        reducoes=dict(x - y),
    )


def relatorio(buffers):
    reg = []
    for buf in buffers:
        ident, r = analisar(buf)
        if reg:
            confirmar(ident and ident == anterior)
        anterior = ident
        reg.append(r)
    confirmar(reg)
    reg.sort(key=lambda r: r["inicio_perfis"])
    for a, b in zip(reg, reg[1:]):
        confirmar(a["inicio_perfis"] != b["inicio_perfis"])
        b["comparacao_com_anterior"] = comparar(a, b)
    rgb = [p for r in reg for p in r["rgb"]]
    total = dict(
        arquivos=len(reg),
        perfis=8 * len(reg),
        perfis_RGB=len(rgb),
        escuro_compativel=sum(p["escuro_hipotese"] for p in rgb),
        branco_A_compativel=sum(p["branco_A_hipotese"] for p in rgb),
        primeiro_pixel_acima_de_10={
            str(ppi): dict(
                sorted(
                    collections.Counter(
                        str(v)
                        for p in rgb
                        if p["ppi"] == ppi
                        for v in p["primeiro_pixel_acima_de_10"]
                    ).items()
                )
            )
            for ppi in (600, 1200)
        },
        assinaturas_RGB=[sum(p["assinaturas_0006"][i] for p in rgb) for i in range(3)],
    )
    if len(reg) > 1:
        total["comparacao_entre_extremos"] = comparar(reg[0], reg[-1])
    return dict(
        escopo="Leitura de registros históricos. Não determina uso nem aprovação da R04.",
        resumo=total,
        registros=reg,
    )


def conferir_x86(caminhos, saida, dll):
    """Teste opcional das decisões de limiar via emulador R06."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "r06/basico"))
    from basico import Basico, perfis

    m = Basico(dll)
    m.iniciar()
    m.limites()
    index = {r["inicio_perfis"]: r for r in saida["registros"]}
    total = 0
    for arquivo in caminhos:
        stamp = analisar(arquivo.read_bytes())[1]["inicio_perfis"]
        r = index[stamp]
        for x, dpi, corr in perfis(arquivo):
            if x.shape[-1] != 3:
                continue
            a = next(t for t in r["rgb"] if (t["ppi"], t["corrigido"]) == (dpi, corr))
            v = m.validar(x, 0, dpi // 25)
            confirmar(a["escuro_hipotese"] == (v["falha_escuro"] is None))
            if a["escuro_hipotese"]:
                confirmar(
                    a["centro_A"] == v["branco_x86"]
                    and a["branco_A_hipotese"] == (not v["falha_branco"])
                )
            total += 1
    confirmar(total == saida["resumo"]["perfis_RGB"])
    saida["resumo"]["perfis_conferidos_x86"] = total


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "arquivos",
        type=Path,
        nargs="+",
        help="SCANdump local ou pasta com arquivos .con",
    )
    cli.add_argument(
        "--dll",
        type=Path,
        help="ScanTrustWorker.dll x86 do WIDEsystem 5.7.4 para conferir os testes de sinal",
    )
    args = cli.parse_args()
    try:
        caminhos = [
            p
            for f in args.arquivos
            for p in (sorted(f.glob("*.con")) if f.is_dir() else [f])
        ]
        saida = relatorio(p.read_bytes() for p in caminhos)
        if args.dll:
            conferir_x86(caminhos, saida, args.dll)
        print(json.dumps(saida, indent=2, ensure_ascii=False))
    except (OSError, ValueError, KeyError, struct.error, IndexError):
        sys.exit(
            "Falha na leitura. Confira os arquivos .con do i3650s, a presença dos oito perfis, datas distintas e se todos pertencem à mesma unidade."
        )
