"""Estudo CAMP do HD Ultra i3650s. Leitura local, sem conectar ao scanner.
Uso: python ler_diagnostico.py --firmware HDUltra.zip arquivo1.con arquivo2.con
O argumento --firmware é opcional e requer cabarchive 0.2.5.
"""

import argparse
import hashlib
import json
import re
import struct
from pathlib import Path
from zipfile import ZipFile


def exigir(ok, mensagem):
    if not ok:
        raise ValueError(mensagem)


def parametros(bloco):
    return dict(l.split(b"=", 1) for l in bloco.splitlines() if b"=" in l)


def analisar_con(b):
    exigir(b.startswith(b"[SCANdump]\n"), "Informe um SCANdump Contex.")
    p = int(parametros(b[:50])[b"DataPointer"])
    exigir(0 < p <= len(b), "Tamanho do cabeçalho inválido.")
    pastas = {}
    for linha in b[:p].splitlines()[2:]:
        if not linha:
            continue
        nome, n = linha.rsplit(b"=", 1)
        n = int(n)
        exigir(0 <= n <= len(b) - p, "Bloco truncado.")
        pastas[nome] = (p, b[p : p + n])
        p += n
    exigir(p == len(b), "Dados extras no fim.")
    exigir(b"HD Ultra i3650s" in pastas[b"Statistics.txt"][1], "Confirme o modelo do equipamento.")
    blocos = []
    for nome, (inicio, buf) in pastas.items():
        if not re.fullmatch(rb"Oscil_(un)?adjust_(Gray_)?(600|1200)\.con", nome):
            continue
        exigir(buf.startswith(b"[Oscilloscope]\n"), "Faltou cabeçalho de osciloscópio.")
        dp = int(parametros(buf[:50])[b"DataPointer"])
        h = parametros(buf[:dp])
        exigir(len(buf) - dp == int(h[b"Width"]), "Comprimento do perfil inesperado.")
        nc = int(h[b"CameraCount"])
        exigir(nc == 5, "É necessária uma captura das cinco câmeras.")
        px = [int(h[b"Camera" + bytes([a]) + b"Pix"]) for a in range(65, 65 + nc)]
        exigir(sum(px) == int(h[b"Width"]), "Soma de amostras incorreta.")
        ws = h[b"ProgramVersion"]
        exigir(re.fullmatch(rb"[0-9.]+", ws), "Versão inválida.")
        blocos.append(
            dict(
                bloco=nome.decode(),
                offset_campo_no_con=inicio + buf[:dp].index(b"ScannerWidth("),
                ws=ws.decode(),
                build_ws=int(h[b"ProgramBuild"].split()[-1]),
                firmware=int(h[b"FirmwareBuild"]),
                geracao=int(h[b"Generation"]),
                familia=int(h[b"ScannerFamily"]),
                n=nc,
                largura_1200=int(h[b"ScannerWidth(1/1200)"]),
                amostras_por_camera=px,
            )
        )
    exigir(len(blocos) == 8, "Esperados oito perfis.")
    comuns = {}
    for k in ("ws", "build_ws", "firmware", "geracao", "familia", "n", "largura_1200"):
        exigir(len(set(x[k] for x in blocos)) == 1, "Divergência entre perfis em " + k)
        comuns[k] = blocos[0][k]
    largura = comuns["largura_1200"] / 1200
    # 1.105 mm é a largura nominal do modelo CAMP refilado.
    margem = (1105 - 25.4 * largura) / 2
    return dict(
        modelo="HD Ultra i3650s",
        blocos=len(blocos),
        campos_comuns=comuns,
        largura_pol=largura,
        largura_mm=round(25.4 * largura, 4),
        largura_pol_dividida_por_cameras=largura / comuns["n"],
        janela_centrada_hipotetica_mm=[round(margem, 4), round(1105 - margem, 4)],
        bytes_sm_log=len(pastas[b"SM.log"][1]) if b"SM.log" in pastas else None,
        codigos_55_no_errorlog=sorted(
            set(
                t.decode()
                for t in re.findall(rb"Error\s*:\s*(55-\d+)\b", pastas.get(b"ErrorLog.txt", (0, b""))[1])
            )
        ),
        perfis=[
            {k: x[k] for k in ("bloco", "offset_campo_no_con", "amostras_por_camera")} for x in blocos
        ],
    )


def analisar_fw(zip_fw):
    import cabarchive

    with ZipFile(zip_fw) as z:
        exe = z.read("FW_ctx_3-5-1-015_b057947.exe")
    sha = lambda b: hashlib.sha256(b).hexdigest()
    exigir(
        sha(exe) == "8c2c445f50130eebc048b6239b665c8365f6f9d930c53ae27e5c06c8bc594c93",
        "Outra versão do instalador.",
    )
    off = exe.index(b"MSCF", 290816)
    (tam,) = struct.unpack_from("<I", exe, off + 8)
    cab = cabarchive.CabArchive(exe[off : off + tam])
    alvo = "niosfw-003-3-5-1-1113.ctx"
    b = next(f.buf for nome, f in cab.items() if nome.lstrip("\\") == alvo)
    exigir(
        sha(b) == "6201a854e095cfc29aa669c043b5ad03bb17f263725660e8f058c4120fc1b36e",
        "Outra imagem Nios.",
    )
    # Cada registro tem seis inteiros little-endian, com ponteiro de texto no 5º.
    erros = []
    for p, codigo in [(0x19E3AF, 40139), (0x19E5BF, 40262), (0x19E5D7, 40263)]:
        num, _, _, _, desc, _ = struct.unpack_from("<6I", b, p)
        q = desc - 0x02000000 + 0x5B
        exigir(num == codigo and 0 <= q < len(b), "Registro não confirmado.")
        erros.append(
            dict(
                codigo=num,
                registro=hex(p),
                texto=hex(q),
                descricao=b[q : b.index(b"\0", q)].decode("ascii"),
            )
        )
    return dict(
        fonte="https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/Scanner/HD%20Ultra/FW_ctx_3-5-1-015_b057947.zip",
        exe_sha256=sha(exe),
        imagem=alvo,
        imagem_sha256=sha(b),
        erros_na_tabela=erros,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("arquivos", nargs="*", type=Path)
    ap.add_argument("--firmware", type=Path)
    args = ap.parse_args()
    saida = {"scandump": [analisar_con(p.read_bytes()) for p in args.arquivos]}
    if args.firmware:
        saida["firmware"] = analisar_fw(args.firmware)
    print(json.dumps(saida, indent=2, ensure_ascii=False))
